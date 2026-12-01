"""Regression checks against the exact release ZIP; no game or save writes.

Set CARMILLA_0411_ZIP to the revised 0.4.11 archive for asset/package checks.
The archive is intentionally not committed to the source repository.
"""

import os
import struct
import tomllib
import zipfile
from pathlib import Path

import pytest

from rsmm.engine import entity_parts as P
from rsmm.engine.entity_graph_edit import EntityFile
from rsmm.engine.talent_values import tier_values
from rsmm.engine.talent_writer import link_to
from rsmm.engine.text_patches import parse_text_bytes
from tools.carmilla_rework import native_hooks as N
from tools.carmilla_rework import resource_rework as R
from tools.carmilla_rework import revise_0412 as fix


@pytest.fixture(scope="module")
def source():
    path = os.environ.get("CARMILLA_0411_ZIP")
    if not path:
        pytest.skip("Set CARMILLA_0411_ZIP to the revised 0.4.11 ZIP")
    return Path(path)


@pytest.fixture(scope="module")
def raw(source):
    return fix.read_source(source)[1]


@pytest.fixture(scope="module", params=[False, True], ids=["without-paid-tap", "default"])
def patched(raw, request):
    return request.param, *fix.patch_entities(raw, boiling=request.param)


def gate_tests(e, name):
    data = P.decode(e.component(name))
    test = data["test"]
    assert test[8:10] == b"\x00\x01"  # native AND combiner
    count = struct.unpack_from("<I", test, 10)[0]
    assert count == 2
    ids = struct.unpack_from("<2I", test, 14)
    assert all(e._class(i) == "oCEntityCpntSimpleBoolTestSettings" for i in ids)
    return data, [P._num(bytes(e.objects[i]), 4) for i in ids]


def evaluate_state_tests(tests, states):
    result = []
    for test in tests:
        value = states[test.source.guid]
        assert test.type == P.BOOL
        assert test.key in (0x0FD2832A, 0x0FD2833C)
        result.append(value if test.key == 0x0FD2832A else not value)
    return all(result)


@pytest.mark.parametrize("cruel,mp,expected", [
    (False, False, False), (False, True, False),
    (True, False, True), (True, True, False),
])
def test_serialized_cruel_predicate(patched, cruel, mp, expected):
    _, assets, _ = patched
    e = EntityFile(assets[fix.BASE])
    gate, tests = gate_tests(e, fix.MP_GATE)
    assert e.component(fix.MP_GATE).flags == 0x101
    assert gate["on_true"] == P.Link()  # no event / state side effect
    assert [t.source for t in tests] == [link_to(e, fix.CRUEL_FLAG), link_to(e, fix.MP_EVENT)]
    assert evaluate_state_tests(tests, {
        e.component(fix.CRUEL_FLAG).guid: cruel,
        e.component(fix.MP_EVENT).guid: mp,
    }) is expected
    modifier = P._num(bytes(e.objects[fix.cruel_debuff(e)]), 4)
    assert modifier.source == link_to(e, fix.MP_GATE)
    assert modifier.key == 0x103B05AF  # tester accessor, not state-active accessor


def test_only_allowlisted_existing_objects_change(raw, patched):
    boiling, assets, report = patched
    for key in (fix.BASE, fix.UPDATE, fix.ORB):
        before, after = EntityFile(raw[key]), EntityFile(assets[key])
        allowed = set()
        if key == fix.BASE:
            allowed |= {before.component(n).index - 1 for n in (
                N.POWER_INTERRUPT, N.BOILING_TEST, N.BOILING_PROC)}
            allowed.add(fix.cruel_debuff(before))
            allowed.add(before.component(fix.ONSLAUGHT_TIMER).index - 1)
            allowed |= {before.component(n).index - 1 for n in (
                fix.FINISHER_RATIO, fix.FINISHER_BLOOD, fix.ATTACK_STAGGER)}
            allowed |= {before.component(n).index - 1 for n in (
                R.PUNCTURE, "Blood Gain Selector", "Skill String Desc Dash Blood",
                "Ignite Explosion Damage", R.RESERVE_AMOUNT, R.RESERVE,
                "Event Blood Gain", "Event Blood Consume All")}
            store = before.component("Blood Gain Operation Store").index - 1
            multiplier = before.component("Blood Gain Multiplier Selector").guid
            allowed |= {i for i in before.subtree({store}) if multiplier in before.objects[i]}
        if key != fix.UPDATE:
            allowed |= explosion_markers(before)
        if boiling and key != fix.ORB:
            allowed.add(before.component(fix.LIFE_TAP_PAID).index - 1)
        assert fix.changed_existing(before, after) == allowed
        assert EntityFile(assets[key]).to_bytes() == assets[key]
        assert report["entity_check"][key] == []
    # This includes the attack budget, combo steps, native MP event and source
    # selector, normal damage routing/Heartbreak damage and MP/Cruel rarity curves.
    e, out = EntityFile(raw[fix.BASE]), EntityFile(assets[fix.BASE])
    for name in (fix.MP_SHORTCUT, fix.CRUEL_AMOUNT, fix.MP_EVENT, fix.MP_DAMAGE):
        assert e.component(name).body == out.component(name).body
    assert "int 3" in fix.field(out, fix.MP_SHORTCUT, "entries").items[0].text


def test_onslaught_extends_only_armed_duration(raw, patched):
    _, assets, report = patched
    before, after = EntityFile(raw[fix.BASE]), EntityFile(assets[fix.BASE])
    old = P.decode(before.component(fix.ONSLAUGHT_TIMER))
    new = P.decode(after.component(fix.ONSLAUGHT_TIMER))
    assert old.pop("duration") == P.Num.f32(3.0)
    assert new.pop("duration") == P.Num.f32(6.0)
    assert old == new  # same expiry, pause and armed-state semantics
    assert new["state"] == link_to(after, "State Skill Attack Special Rush Flag")
    for component in before.graph().components:
        if component.group == "Skill Attack Special Rush" and component.name != fix.ONSLAUGHT_TIMER:
            for oid in before.subtree({component.index - 1}):
                assert before.objects[oid] == after.objects[oid]
    assert report["onslaught_arming_window_seconds"] == 6.0


def test_finisher_buff_preserves_regular_hits_and_ultimate_routing(raw, patched):
    _, assets, report = patched
    before, after = EntityFile(raw[fix.BASE]), EntityFile(assets[fix.BASE])
    def number(e, name):
        return P.decode(e.component(name))["value"].number()
    ordinary = "Basic Attack Damage Default Multiplier Value"
    old_damage = 10 * number(before, ordinary) * (1 + number(before, fix.FINISHER_RATIO))
    new_damage = 10 * number(after, ordinary) * (1 + number(after, fix.FINISHER_RATIO))
    assert new_damage == pytest.approx(old_damage * 1.25)
    assert new_damage == pytest.approx(30)
    assert number(after, fix.FINISHER_BLOOD) == number(before, fix.FINISHER_BLOOD) * 1.25 == 5
    old_entries = fix.field(before, fix.ATTACK_STAGGER, "entries").items
    new_entries = fix.field(after, fix.ATTACK_STAGGER, "entries").items
    assert new_entries[0].text == old_entries[0].text.replace("f32 8", "f32 10")
    assert [f.text for f in new_entries[1:]] == [f.text for f in old_entries[1:]]
    # Arithmetic/card links, ordinary strikes and the separate ultimate values
    # are preserved, except the already-approved Puncture marker removal.
    # Changing a shared damage event would violate this check.
    markers = explosion_markers(before)
    for name in (ordinary, "Blood Gain Default", "Basic Attack Damage",
                 "Basic Attack Damage Finisher Multiplier Operation", "Basic Attack String Desc",
                 "Basic Attack Supposed Damage Operation",
                 "Basic Attack Supposed Blood Gain Operation",
                 "Ultimate 2 Basic Attack Damage Finisher Multiplier Operation",
                 "Skill Ultimate 1 Combo Pike Damage Multiplier Operation"):
        for i in before.subtree({before.component(name).index - 1}):
            if i not in markers:
                assert before.objects[i] == after.objects[i]
    assert report["normal_claw_chain"] == {
        "hits": 5, "level_1_base_damage": 54, "blood": 13, "stagger": 18}


@pytest.mark.parametrize("owned,already_procced,expected", [
    (False, False, False), (False, True, False),
    (True, False, True), (True, True, False),
])
def test_boiling_is_owned_one_shot_after_payment(raw, owned, already_procced, expected):
    assets, _ = fix.patch_entities(raw, boiling=True)
    base = EntityFile(assets[fix.BASE])
    gate, tests = gate_tests(base, fix.BOILING_GATE)
    assert base.component(fix.BOILING_GATE).flags == 0x10001
    assert gate["on_true"] == link_to(base, fix.BOILING_PROC)
    assert evaluate_state_tests(tests, {
        base.component(fix.BOILING_OWNED).guid: owned,
        base.component(fix.BOILING_PROC).guid: already_procced,
    }) is expected
    for key in (fix.BASE, fix.UPDATE):
        old, new = EntityFile(raw[key]), EntityFile(assets[key])
        before = P.decode(old.component(fix.LIFE_TAP_PAID))
        after = P.decode(new.component(fix.LIFE_TAP_PAID))
        assert after.pop("activates") == [*before.pop("activates"), link_to(base, fix.BOILING_GATE)]
        assert before == after
    # Every native cost, cooldown, eligibility, input and regeneration component
    # is covered by the exhaustive object allowlist test above.


def test_bad_source_never_writes(tmp_path):
    source = tmp_path / "wrong.zip"
    output = tmp_path / "out.zip"
    source.write_bytes(b"wrong revision")
    with pytest.raises(ValueError, match="Expected the revised"):
        fix.revise(source, output)
    assert not output.exists()
    assert not output.with_suffix(".checks.json").exists()


@pytest.mark.parametrize("existing", ["out.zip", "out.checks.json"])
def test_existing_output_never_overwritten(tmp_path, existing):
    saved = tmp_path / existing
    saved.write_bytes(b"keep")
    with pytest.raises(ValueError, match="Refusing to overwrite"):
        fix.revise(tmp_path / "no-input-needed.zip", tmp_path / "out.zip")
    assert saved.read_bytes() == b"keep"


@pytest.mark.parametrize("boiling", [False, True])
def test_package_is_reproducible_and_preserves_unrelated_members(source, raw, tmp_path, boiling):
    a, b = tmp_path / "a.zip", tmp_path / "b.zip"
    source_hash = fix.sha(source.read_bytes())
    checks = fix.revise(source, a, boiling=boiling)
    fix.revise(source, b, boiling=boiling)
    assert a.read_bytes() == b.read_bytes()
    assert fix.sha(source.read_bytes()) == source_hash == fix.SOURCE_SHA256
    assert checks["lint"]["errors"] == 0
    assert not checks["checks"]["live_playtest"]
    with zipfile.ZipFile(a) as z:
        assert set(z.namelist()) == set(raw)
        assert not any(n.endswith(".py") for n in z.namelist())
        for name in checks["unchangedMembers"]:
            assert z.read(name) == raw[name]
        assert z.read(fix.PREFIX + "init.lua") == raw[fix.PREFIX + "init.lua"]
        manifest = tomllib.loads(z.read(fix.PREFIX + "manifest.toml").decode())
        assert manifest["mod"]["version"] == "0.4.12"
        banks = [n for n in z.namelist() if "LocalText.gen.Lang" in n]
        assert len(banks) == 13
        for name in banks:
            before = parse_text_bytes(raw[name], Path(name)).entries
            after = parse_text_bytes(z.read(name), Path(name)).entries
            assert {i for i, (x, y) in enumerate(zip(before, after, strict=True)) if x != y} == (
                {18, 20, 28, 40}
            )
            assert after[18] == "• Maximum #BLOOD@ and #BLOOD@ generation increased by &+{0}%~"
            assert after[38] == before[38]  # vanilla Cruel Strike in all languages
            assert after[28] == "• Each kill grants Carmilla &{0}~ #BLOOD@"
            assert after[78] == before[78]  # vanilla Mass Punishment, in each language
            assert after[40] == before[40].replace("within 3 seconds", "within 6 seconds")
        notes = z.read(fix.PREFIX + "PATCH-NOTES.md").decode()
        assert "within **6 seconds**" in notes
        assert "within 3 seconds" not in notes
        assert "BR-READY-01 are superseded" in notes
        assert "remains UNFINISHED" in notes
        assert "untested repair, not a confirmed fix" in notes
        assert fix.changes_from_base_game(boiling=boiling) in notes


def explosion_markers(e):
    return {i for i in range(len(e.objects))
            if e._class(i) == "oCDtDamageDebuffSettings"
            and any(t.kind == "ref" and t.text.endswith("\\Puncture Death Explosion Marker")
                    for t in fix.entity_graph.tokens(fix.subcomponent(e, i)))}


def test_puncture_disables_only_explosion_conditions(raw, patched):
    _, assets, report = patched
    for key, count in ((fix.BASE, 4), (fix.ORB, 2)):
        before, after = EntityFile(raw[key]), EntityFile(assets[key])
        markers = explosion_markers(before)
        assert len(markers) == count
        for i in markers:
            a, b = bytes(before.objects[i]), bytes(after.objects[i])
            old, new = P._num(a, 4), P._num(b, 4)
            assert new.type == P.BOOL and new.value == b"\0" and new.source is None
            assert a[4 + len(P.num_bytes(old, before._class_index)):] == (
                b[4 + len(P.num_bytes(new, after._class_index)):])
    e = EntityFile(assets[fix.BASE])
    override = e.component("Ignite Explosion Damage").override
    assert override is None or not any(override.guid)
    assert report["puncture_death_explosions_disabled"]


def test_puncture_routes_each_kill_through_native_gain(raw, patched):
    _, assets, _ = patched
    e = EntityFile(assets[fix.BASE])
    old = EntityFile(raw[fix.BASE])
    listener = P.decode(e.component(R.PUNCTURE_LISTENER))
    assert listener["event"] == "ENEMY_KILLED"
    assert listener["flag_190"] == listener["mode_191"] == 0  # self, no broadcast
    assert listener["while_state?"] == P.Link()  # no BLEED gate
    assert listener["on_event"] == link_to(e, R.PUNCTURE_EVENT)
    owned = P.decode(e.component(R.PUNCTURE))
    assert owned["while_active"] == [link_to(e, R.PUNCTURE_LISTENER)]
    pulse = P.decode(e.component(R.PUNCTURE_EVENT))
    assert pulse["mode"] == 0  # matches native repeatable gain event
    assert pulse["activates"] == [link_to(e, "Event Blood Gain")]
    assert e.component(R.PUNCTURE_EVENT).is_event
    assert owned["on_exit?"] == []
    assert not any(c.name == "State Puncture Blood Gain Routing" for c in e.graph().components)
    entries = P.decode(e.component("Blood Gain Selector"))["entries"]
    previous = P.decode(old.component("Blood Gain Selector"))["entries"]
    assert struct.unpack_from("<I", entries)[0] == struct.unpack_from("<I", previous)[0] + 1
    pos = 12  # count, entry BEGIN, class id
    cond = P._num(entries, pos)
    pos += len(P.num_bytes(cond, e._class_index))
    amount = P._num(entries, pos)
    pos += len(P.num_bytes(amount, e._class_index)) + 4
    assert cond.source == link_to(e, R.PUNCTURE_EVENT) and cond.key == 0x0FD2832A
    assert amount.source == link_to(e, R.PUNCTURE_AMOUNT) and amount.key == 0x0FD2C965
    assert entries[pos:] == previous[4:]  # every ordinary gain branch preserved
    # Regression: a float rarity selector read through the integer accessor
    # was structurally valid but granted no BLOOD in the author's live test.
    selector = e.component(R.PUNCTURE_AMOUNT)
    assert struct.unpack_from("<I", selector.body, 7)[0] == 1
    tiers = tier_values(assets[fix.BASE], R.PUNCTURE_AMOUNT)
    assert all(tiers[t][2] == P.INT for t in R.RARITIES)
    card = e.component("Skill String Desc Dash Blood")
    slot = fix.field(e, card.name, "obj_4")
    card_value = P._num(card.body, slot.offset + 12)
    assert card_value.type == P.INT and card_value.key == 0x0FD2C965
    # Native gain storage, maximum clamp, BLOOD UI event and health logic remain.
    for name in ("Blood Current Store",
                 "Blood Gain Multiplier Selector", "Blood Current Selector", "Blood Max Operation"):
        for i in old.subtree({old.component(name).index - 1}):
            assert old.objects[i] == e.objects[i]


def test_resource_curves_and_native_reserve_card(raw, patched):
    _, assets, report = patched
    e, old = EntityFile(assets[fix.BASE]), EntityFile(raw[fix.BASE])
    for name, values in ((R.PUNCTURE_AMOUNT, R.KILL_BLOOD),
                         (R.RESERVE_PERCENT, R.RESERVE_BONUS),
                         (R.RESERVE_AMOUNT, [x / 100 for x in R.RESERVE_BONUS])):
        tiers = tier_values(assets[fix.BASE], name)
        assert [tiers[t][1] for t in R.RARITIES] == pytest.approx(values)
    for name in ("Skill Controller Passive Blood Reserve",
                 "Skill String Desc Passive Blood Reserve",
                 "Skill Passive Blood Reserve Extra Multiplier Operand", "Blood Max Operation",
                 "Blood Gain Heal Operation Store", "Blood Loss Operation Store"):
        assert e.component(name).body == old.component(name).body
    names = {c.name for c in e.graph().components}
    assert "Blood Reserve Trait Refresh" not in names
    assert "Blood Reserve Clear Trait Cooldown" not in names
    assert report["blood_reserve_full_normal_form_trait_reset"] is False
    assert report["blood_reserve_readiness_request"] == "superseded_by_capacity_and_generation"
    assert report["boiling_blood_any_regeneration_bleed"].startswith("unfinished")


class BloodGraph:
    """Small evaluator of serialized native math, selectors and cached stores.

    This tests the written data and event ordering, not a separate model of the
    desired bonus. Native lifecycle/activation semantics still need playtesting.
    """
    def __init__(self, entity, percent, *, owned=True):
        self.e = entity
        self.components = {c.guid: c for c in entity.graph().components}
        self.owned = owned
        self.percent = percent
        self.active = {R.RESERVE: owned, "Event Blood Gain": False,
                       "Event Blood Consume All": False, R.RESERVE_RESET: False}
        self.cache = dict.fromkeys((R.RESERVE_CARRY, R.RESERVE_TOTAL, "Blood Current Store"), 0)

    def num(self, n):
        if n.source is None:
            return n.number()
        c = self.components[n.source.guid]
        if c.cls.endswith("StateSettings"):
            on = self.active.get(c.name, False)
            assert n.key in (0x0FD2832A, 0x0FD2833C)
            return on if n.key == 0x0FD2832A else not on
        if n.key in (0x17AE780B, 0x0FD2C965):
            return int(self.read(c.name))
        assert n.key in (0x17AE7811, 0x0FD2C964, 0x103B05AF)
        return self.read(c.name)

    def node(self, b):
        op, count = struct.unpack_from("<II", b)
        at, values = 8, []
        for _ in range(count):
            _, child = struct.unpack_from("<Ii", b, at)
            n = P._num(b, at + 8)
            at += 8 + len(P.num_bytes(n, self.e._class_index))
            value = self.node(bytes(self.e.objects[child])[4:]) if child >= 0 else self.num(n)
            values.append(value)
        if op == R.ADD:
            v = sum(values)
        elif op == R.SUBTRACT:
            v = values[0] - values[1]
        elif op == R.MULTIPLY:
            v = values[0] * values[1]
        elif op == R.DIVIDE:
            v = values[0] / values[1]
        else:
            assert op == 0x17B29BEE  # native maximum-BLOOD clamp = minimum
            v = min(values)
        return struct.unpack("<f", struct.pack("<f", v))[0]

    def read(self, name, *, fresh=False):
        if not fresh and name in self.cache:
            return self.cache[name]
        if name == R.RESERVE_PERCENT:
            return self.percent
        if name == R.RESERVE_AMOUNT:
            return self.percent / 100
        c = self.e.component(name)
        d = P.decode(c)
        if c.cls.endswith("ValueSettings"):
            return self.num(d["value"])
        if c.cls.endswith("ValueOperationsSettings"):
            return self.node(d["operations"][8:])
        if c.cls.endswith("ValueSelectorSettings"):
            data, pos = d["entries"], 4
            for _ in range(struct.unpack_from("<I", data)[0]):
                pos += 8
                cond = P._num(data, pos)
                pos += len(P.num_bytes(cond, self.e._class_index))
                value = P._num(data, pos)
                pos += len(P.num_bytes(value, self.e._class_index)) + 4
                if self.num(cond):
                    integer_mode = struct.unpack_from("<I", c.body, 7)[0]
                    assert value.type == (P.INT if integer_mode else P.F32)
                    return self.num(value)
            return self.num(d["default"])
        assert name == "Blood Reserve Full Meter"
        test = d["test"]
        oid, = struct.unpack_from("<I", test, 14)
        b = bytes(self.e.objects[oid])
        left = P._num(b, 4)
        at = 4 + len(P.num_bytes(left, self.e._class_index))
        right = P._num(b, at)
        at += len(P.num_bytes(right, self.e._class_index))
        assert struct.unpack_from("<I", b, at)[0] == 5
        return self.num(left) <= self.num(right)

    def gain(self, amount):
        self.cache["Blood Gain Selector"] = amount
        self.active["Event Blood Gain"] = True
        for link in P.decode(self.e.component("Event Blood Gain"))["activates"]:
            c = self.components[link.guid]
            if c.name == "Blood Gain Selector":
                continue  # caller selects a native source (hit, finisher, kill, SPECIAL)
            numeric = ("ValueSettings", "ValueSelectorSettings", "ValueOperationsSettings")
            if c.cls.endswith(numeric):
                self.cache[c.name] = self.read(c.name, fresh=True)
        self.active["Event Blood Gain"] = False
        return self.cache["Blood Current Store"]

    def clear(self, event):
        self.active[event] = True
        for link in P.decode(self.e.component(event))["activates"]:
            name = self.components[link.guid].name
            self.cache[name] = self.read(name, fresh=True)
        self.active[event] = False


@pytest.mark.parametrize("percent", R.RESERVE_BONUS)
def test_reserve_serialized_gains_keep_same_fill_count_and_fraction(patched, percent):
    _, assets, _ = patched
    e = EntityFile(assets[fix.BASE])
    model = BloodGraph(e, percent)
    assert model.read("Blood Max Operation Value") == 100 + percent
    for i in range(1, 51):
        assert model.gain(2) == (i * 2 * (100 + percent)) // 100
        if i < 50:
            assert model.cache[R.RESERVE_CARRY] == (i * 2 * (100 + percent)) % 100
    assert model.cache[R.RESERVE_CARRY] == 0
    # Mixed sources: normal strikes, boosted finisher, SPECIAL and kill gain.
    for kill in R.KILL_BLOOD:
        model = BloodGraph(e, percent)
        total = 0
        for gain in (2, 2, 5, 30, kill):
            total += gain
            assert model.gain(gain) == total * (100 + percent) // 100


def test_reserve_unowned_overflow_consumption_and_ownership_resets(patched):
    _, assets, _ = patched
    e = EntityFile(assets[fix.BASE])
    model = BloodGraph(e, 30, owned=False)
    assert model.read("Blood Max Operation Value") == 100
    assert model.gain(7) == 7
    assert model.cache[R.RESERVE_CARRY] == 0
    model = BloodGraph(e, 30)
    assert model.gain(101) == 130
    assert model.cache[R.RESERVE_CARRY] == 0
    model.clear("Event Blood Consume All")
    assert model.cache["Blood Current Store"] == model.cache[R.RESERVE_CARRY] == 0
    assert model.gain(2) == 2
    assert model.cache[R.RESERVE_CARRY] == 60
    model.clear("Event Blood Consume All")
    assert model.gain(2) == 2  # no prior fractional credit after death/consume-all
    for hook in ("activates", "on_exit?"):
        assert link_to(e, R.RESERVE_RESET) in P.decode(e.component(R.RESERVE))[hook]
        model.clear(R.RESERVE_RESET)
        assert model.cache[R.RESERVE_CARRY] == 0
    # Deathdoor already invokes the shared consume-all path; no separate timer.
    assert link_to(e, "Event Blood Consume All") in P.decode(
        e.component("Child State Deathdoor In"))["activates"]


class PredicateGraph:
    """Evaluate the written predicates with controlled inputs, not the game loop."""

    def __init__(self, entity, values):
        self.e = entity
        self.values = values
        self.components = {c.guid: c for c in entity.graph().components}

    def num(self, n):
        if n.source is None:
            return n.number()
        name = n.source.path.rsplit('\\', 1)[-1]
        pair = (name, n.key)
        if pair in self.values:
            return self.values[pair]
        if name in self.values:
            value = self.values[name]
        elif n.key == 0x103B05AF:
            return self.test(name)
        else:
            value = P.decode(self.components[n.source.guid])["value"].number()
        return not value if n.key == 0x0FD2833C else value

    def test(self, name):
        b = P.decode(self.e.component(name))["test"]
        count = struct.unpack_from('<I', b, 10)[0]
        ids = struct.unpack_from(f'<{count}I', b, 14)
        results = []
        for oid in ids:
            sub = bytes(self.e.objects[oid])
            a = P._num(sub, 4)
            at = 4 + len(P.num_bytes(a, self.e._class_index))
            if self.e._class(oid) == 'oCEntityCpntFloatTestSettings':
                v = P._num(sub, at)
                at += len(P.num_bytes(v, self.e._class_index))
                assert struct.unpack_from('<I', sub, at)[0] == 4
                result = self.num(a) >= self.num(v)
            else:
                assert self.e._class(oid) == 'oCEntityCpntSimpleBoolTestSettings'
                negate = struct.unpack_from('<I', sub, at)[0]
                assert negate in (0, 1)
                result = bool(self.num(a)) != bool(negate)
            results.append(result)
        assert b[8] == 0 and b[9] in (0, 1)
        return all(results) if b[9] else any(results)


def test_life_tap_does_not_cancel_power_but_other_buttons_still_can(raw, patched):
    _, assets, report = patched
    e, old = EntityFile(assets[fix.BASE]), EntityFile(raw[fix.BASE])
    # Native states, health payment, eligibility and Update6 fresh-press/cooldown
    # logic remain byte-identical; only voluntary POWER interruption is gated.
    for name in ('State Primary Ability', 'State Primary Ability Loop',
                 'Event Primary Reset Chronometer', 'Primary Ability Orb Entity Listener',
                 'Trait Ability Controller Selector', 'Trait Life Tap Controller',
                 'Skill Trait Life Tap Self Damage', 'Primary Ability Controller'):
        assert old.component(name).body == e.component(name).body
    actions = (0x15E13A3B, 0x15E13A3F, 0x15E13A41, 0x15E13A45, 0x183A61A8)
    for loop in (False, True):
        for life_tap_mode in (False, True):
            for held in (False, True):
                for other in (None, *actions):
                    values = {('Hero Controller', k): k == other for k in actions}
                    values.update({('Hero Controller', 0x15E13A43): held,
                                   ('Hero Controller', 0x15E13A3D): True,
                                   'State Primary Ability Loop': loop,
                                   'Trait Abillity Is Life Tap Condition': life_tap_mode})
                    assert PredicateGraph(e, values).test(N.POWER_INTERRUPT) == (
                        loop and (not life_tap_mode or not held or other is not None))
    assert report['life_tap_power_continuity'].endswith('needs_live_retest')


def test_boiling_replenishes_only_after_expiry_and_is_bounded(raw, patched):
    _, assets, report = patched
    e, old = EntityFile(assets[fix.BASE]), EntityFile(raw[fix.BASE])
    # Health-consumption ownership and native grant values/FX do not change.
    for name in ('State Blood Use Consuming Health', 'Skill Passive Life Use Regen Modifier',
                 'Skill Passive Life Use Regen Selector', 'Skill Passive Life Use Regen Time'):
        for i in old.subtree({old.component(name).index - 1}):
            assert old.objects[i] == e.objects[i]
    for owned in (False, True):
        for elapsed in (0, 0.9, 1, 10):
            for regen in (False, True):
                for locked in (False, True):
                    graph = PredicateGraph(e, {
                        fix.BOILING_OWNED: owned,
                        'Blood Use Consuming Health Chronometer': elapsed,
                        'State Has Regeneration Modifier': regen,
                        N.REFRESH_LOCK: locked,
                    })
                    assert graph.test(N.BOILING_TEST) == (
                        owned and elapsed >= 1 and not regen and not locked)
    before = P.decode(old.component(N.BOILING_PROC))
    after = P.decode(e.component(N.BOILING_PROC))
    assert after['activates'] == [*before['activates'], link_to(e, N.REFRESH_LOCK)]
    assert after['deactivates?'] == []
    timer = P.decode(e.component(N.REFRESH_TIMER))
    assert timer['duration'] == P.Num.f32(1)
    assert timer['state'] == link_to(e, N.REFRESH_LOCK)
    assert e.component(N.REFRESH_LOCK).flags == 0x1
    assert report['boiling_blood_any_regeneration_bleed'].startswith('unfinished')
    # Do not quietly ship the generic stat: self/status/prop exclusions unproven.
    for c in e.graph().components:
        if c.cls == 'oCEntityCpntModifierSettings':
            assert P.decode(c)['modifier_id'] != 0x174B6AD8
