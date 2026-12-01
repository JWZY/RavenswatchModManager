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


@pytest.fixture(scope="module", params=[False, True], ids=["default", "with-boiling"])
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
            allowed.add(fix.cruel_debuff(before))
            allowed.add(before.component(fix.ONSLAUGHT_TIMER).index - 1)
            allowed |= {before.component(n).index - 1 for n in (
                fix.FINISHER_RATIO, fix.FINISHER_BLOOD, fix.ATTACK_STAGGER)}
            allowed |= {before.component(n).index - 1 for n in (
                R.PUNCTURE, "Blood Gain Selector", "Skill String Desc Dash Blood",
                "Ignite Explosion Damage", "Skill Controller Passive Blood Reserve",
                "Skill String Desc Passive Blood Reserve")}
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
                {18, 20, 28, 38, 40} if boiling else {18, 28, 38, 40}
            )
            assert "normal form" in after[18] and "seconds" in after[18]
            assert after[28] == "• Each kill grants Carmilla &{0}~ #BLOOD@"
            assert after[78] == before[78]  # vanilla Mass Punishment, in each language
            assert after[40] == before[40].replace("within 3 seconds", "within 6 seconds")
        notes = z.read(fix.PREFIX + "PATCH-NOTES.md").decode()
        assert "within **6 seconds**" in notes
        assert "within 3 seconds" not in notes
        assert "BR-READY-01) remains unfinished" in notes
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
    for name in ("Event Blood Gain", "Blood Gain Operation Store", "Blood Current Store",
                 "Blood Gain Multiplier Selector", "Blood Current Selector", "Blood Max Operation"):
        for i in old.subtree({old.component(name).index - 1}):
            assert old.objects[i] == e.objects[i]


def test_resource_curves_and_plain_tooltips(patched):
    _, assets, _ = patched
    e = EntityFile(assets[fix.BASE])
    for name, values, desc in (
        (R.PUNCTURE_AMOUNT, R.KILL_BLOOD, "Skill String Desc Dash Blood"),
        (R.RESERVE_AMOUNT, R.RESET_SECONDS, "Skill String Desc Passive Blood Reserve"),
    ):
        tiers = tier_values(assets[fix.BASE], name)
        assert [tiers[t][1] for t in R.RARITIES] == list(values)
        slot = fix.field(e, desc, "obj_4")
        assert any(t.kind == "ref" and t.text.endswith("\\" + name)
                   for t in fix.entity_graph.tokens(e.component(desc)))
        assert struct.unpack_from("<I", e.component(desc).body, slot.offset + slot.size - 8)[0] == 0


@pytest.mark.parametrize("blood,winged,cooling,expected", [
    (99, False, False, False), (100, False, False, True), (101, False, False, True),
    (100, True, False, False), (100, False, True, False), (100, True, True, False),
    (0, False, False, False),
])
def test_reserve_serialized_full_normal_ready_condition(patched, blood, winged, cooling, expected):
    _, assets, _ = patched
    e = EntityFile(assets[fix.BASE])
    gate = P.decode(e.component(R.RESERVE_TEST))
    combiner = gate["test"]
    assert combiner[8:10] == b"\0\1" and struct.unpack_from("<I", combiner, 10)[0] == 3
    full, form, cooldown = struct.unpack_from("<3I", combiner, 14)
    data = bytes(e.objects[full])
    assert e._class(full) == "oCEntityCpntIntTestSettings"
    left = P._num(data, 4)
    pos = 4 + len(P.num_bytes(left, e._class_index))
    right = P._num(data, pos)
    pos += len(P.num_bytes(right, e._class_index))
    assert left.source == link_to(e, "Blood Max Operation Value")
    assert right.source == link_to(e, "Blood Current Store")
    assert left.key == right.key == 0x0FD2C965
    assert struct.unpack_from("<I", data, pos)[0] == 5  # native <=
    states = {e.component("State Trait Ability Active").guid: winged,
              e.component(R.RESERVE_CD).guid: cooling}
    condition = 100 <= blood and evaluate_state_tests(
        [P._num(bytes(e.objects[i]), 4) for i in (form, cooldown)], states)
    assert condition is expected
    assert gate["on_true"] == link_to(e, R.RESERVE_CD)


def test_reserve_lifecycle_reset_payload_and_life_tap_isolation(raw, patched):
    _, assets, report = patched
    e = EntityFile(assets[fix.BASE])
    assert R.RESERVE in fix.field(e, "Skill Controller Passive Blood Reserve", "ref_3").text
    controller = "Skill Controller Passive Blood Reserve"
    assert R.RESERVE_AMOUNT in fix.field(e, controller, "value_12").text
    gui = fix.field(e, controller, "value_13")
    assert P._num(e.component(controller).body, gui.offset).key == 0x1683197E
    assert P.decode(e.component(R.RESERVE))["while_active"] == [link_to(e, R.RESERVE_TEST)]
    cd = P.decode(e.component(R.RESERVE_CD))
    assert cd["activates"] == [link_to(e, R.RESERVE_TIMER), link_to(e, R.RESERVE_SENDER)]
    assert e.component(R.RESERVE_CD).flags == 1 and cd["mode"] == 2
    timer = P.decode(e.component(R.RESERVE_TIMER))
    assert timer["state"] == link_to(e, R.RESERVE_CD)
    assert timer["duration"].source == link_to(e, R.RESERVE_AMOUNT)
    assert timer["paused?"].source is None and timer["paused?"].value == b"\0"
    cleanup = "Event Blood Reserve Refresh Cleanup"
    assert P.decode(e.component(R.RESERVE))["on_exit?"] == [link_to(e, cleanup)]
    assert P.decode(e.component(cleanup))["deactivates?"] == [
        link_to(e, R.RESERVE_CD), link_to(e, R.RESERVE_TIMER)]
    sender = P.decode(e.component(R.RESERVE_SENDER))
    assert sender["event"] == "CLEAR_TRAIT_CD" and sender["broadcast"] == 0
    assert sender["flag_120"] == 1 and sender["payload"].type == P.BOOL
    assert sender["payload"].value == b"\1"
    target = struct.unpack_from("<I", sender["targets"], 12)[0]
    assert e._class(target) == "oCSelfEntityCollectorSettings"
    for key in (fix.BASE, fix.UPDATE):
        before, after = EntityFile(raw[key]), EntityFile(assets[key])
        for n in ("Trait Life Tap Controller", "Skill Trait Life Tap Cooldown"):
            assert before.component(n).body == after.component(n).body
    assert report["blood_reserve_already_ready_trait_consumes_proc"] is True
