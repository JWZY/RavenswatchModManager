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
from rsmm.engine.talent_writer import link_to
from rsmm.engine.text_patches import parse_text_bytes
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


@pytest.fixture(scope="module", params=[False, True], ids=["mp-only", "mp-and-boiling"])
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
    for key in (fix.BASE, fix.UPDATE):
        before, after = EntityFile(raw[key]), EntityFile(assets[key])
        allowed = set()
        if key == fix.BASE:
            allowed.add(fix.cruel_debuff(before))
        if boiling:
            allowed.add(before.component(fix.LIFE_TAP_PAID).index - 1)
        assert fix.changed_existing(before, after) == allowed
        assert EntityFile(assets[key]).to_bytes() == assets[key]
        assert report["entity_check"][key] == []
    # This includes the attack budget, combo steps, native MP event and source
    # selector, normal/Heartbreak damage, all rarity curves, and all other talents.
    e, out = EntityFile(raw[fix.BASE]), EntityFile(assets[fix.BASE])
    for name in (fix.MP_SHORTCUT, fix.CRUEL_AMOUNT, fix.MP_EVENT, fix.MP_DAMAGE):
        assert e.component(name).body == out.component(name).body
    assert "int 3" in fix.field(out, fix.MP_SHORTCUT, "entries").items[0].text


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
                {20, 38, 78} if boiling else {38, 78}
            )
            assert after[18] == before[18]  # Reserve capacity is still vanilla.
            assert "shortcut" in after[78]
