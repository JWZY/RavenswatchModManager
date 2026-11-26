"""Real-package regression checks; no game installation or apply operation.

Set CARMILLA_REWORK_SOURCE to the reviewed 0.4.2 folder for integration cases.
Without that explicit fixture, only the independent input checks run.
"""

import io
import json
import os
import shutil
import tomllib
import zipfile
from pathlib import Path

import pytest

from rsmm.engine.entity_graph_edit import EntityFile
from rsmm.engine.text_patches import parse_text_bytes
from tools.carmilla_rework import build_fixes as fix

PERCENTAGES = (30, 40, 50, 60)


@pytest.fixture(scope="module")
def source():
    path = os.environ.get("CARMILLA_REWORK_SOURCE")
    if not path:
        pytest.skip("Set CARMILLA_REWORK_SOURCE to the reviewed 0.4.2 package.")
    return Path(path)


@pytest.fixture(scope="module")
def raw(source):
    return fix.read_source(source)


@pytest.fixture(scope="module")
def patched(raw):
    return fix.patch_entities(raw, PERCENTAGES)


@pytest.mark.parametrize("values", [[], [30], [0, 40, 50, 60], [-1, 40, 50, 60],
                                    [30, 40, 50, 101], [30, 50, 40, 60],
                                    [30, 40, 50, float("nan")],
                                    [30, 40, 50, float("inf")]])
def test_invalid_damage_curve_is_rejected(values):
    with pytest.raises(ValueError):
        fix.validate_percentages(values)


def test_approved_damage_curve():
    assert fix.validate_percentages(PERCENTAGES) == PERCENTAGES


def test_modified_input_rejected_before_writing(source, tmp_path):
    copy = tmp_path / "source"
    shutil.copytree(source, copy)
    (copy / "README.md").write_text("Unexpected revision")
    output = tmp_path / "candidate.zip"
    with pytest.raises(ValueError, match="hash mismatch"):
        fix.build(copy, output, PERCENTAGES)
    assert not output.exists()


def test_output_cannot_overwrite_original(source):
    with pytest.raises(ValueError, match="outside the input"):
        fix.build(source, source / "candidate.zip", PERCENTAGES)


def test_existing_output_is_preserved(source, tmp_path):
    output = tmp_path / "candidate.zip"
    output.write_bytes(b"keep this")
    with pytest.raises(ValueError, match="already exists"):
        fix.build(source, output, PERCENTAGES)
    assert output.read_bytes() == b"keep this"


def test_real_graph_and_all_dash_variants(patched):
    _result, report = patched
    assert len(report["dash_selection_cases"]) == 16
    assert report["disabled_bite_effects"] == 5
    assert report["blood_reserve_exit_cleanup"]
    assert not report["gameplay_tested"]
    assert all(not issues for issues in report["delta_entity_check"].values())


def test_no_damage_change_to_actual_bite_or_puncture(raw, patched):
    result, _report = patched
    old, new = (EntityFile(data[fix.BASE], "Hero_Carmilla") for data in [raw, result])
    for name in ["Secondary Ability Attack Damage", "Skill Dash Blood Damage"]:
        a, b = old.component(name), new.component(name)
        assert a.body == b.body
        old_owned = old.subtree({a.index - 1})
        new_owned = new.subtree({b.index - 1})
        assert old_owned == new_owned
        assert [old.objects[n] for n in old_owned] == [new.objects[n] for n in new_owned]


def test_blood_reserve_values_and_threshold_unchanged(raw, patched):
    result, _report = patched
    old, new = (EntityFile(data[fix.BASE], "Hero_Carmilla") for data in [raw, result])
    for name in ["Blood Reserve Above Half Value Tester", "Blood Max Operation",
                 "Skill Passive Blood Reserve Added 058e0a5c Selector",
                 "Skill Passive Blood Reserve Added 058e0a5c Modifier"]:
        a, b = old.component(name), new.component(name)
        assert a.body == b.body
        for oid in old.subtree({a.index - 1}):
            assert old.objects[oid] == new.objects[oid]


def test_callback_regression_is_detected(raw, patched):
    result, _report = patched
    edited = EntityFile(result[fix.BASE], "Hero_Carmilla")
    edited.set_ref(fix.DAMAGE, "ref_33", "Event On Secondary Ability Attack Character Killed")
    broken = {**result, fix.BASE: edited.to_bytes()}
    with pytest.raises(ValueError, match="Bite kill callback remains"):
        fix.verify_entities(broken, raw, PERCENTAGES)


def test_attack_readiness_regression_is_detected(raw, patched):
    result, _report = patched
    edited = EntityFile(result[fix.BASE], "Hero_Carmilla")
    edited.add_ref("State Ultimate 2 Basic Attack", "while_active", fix.RESET)
    broken = {**result, fix.BASE: edited.to_bytes()}
    with pytest.raises(ValueError, match="ATTACK still consumes"):
        fix.verify_entities(broken, raw, PERCENTAGES)


def test_release_is_repeatable_data_only_and_updates_only_onslaught_text(source, raw, tmp_path):
    first, second = tmp_path / "first.zip", tmp_path / "second.zip"
    fix.build(source, first, PERCENTAGES)
    fix.build(source, second, PERCENTAGES)
    assert first.read_bytes() == second.read_bytes()
    assert fix.read_source(source) == raw
    with zipfile.ZipFile(io.BytesIO(first.read_bytes())) as zf:
        prefix = "carmilla-rework/"
        assert len(zf.namelist()) == len(raw) + 1  # validation.json
        assert not any(name.endswith((".py", ".lua", ".exe", ".dll")) for name in zf.namelist())
        manifest = tomllib.loads(zf.read(prefix + "manifest.toml").decode())
        assert manifest["mod"]["version"] == "0.4.3"
        assert manifest["content"][1]["description"] == fix.DESCRIPTION
        report = json.loads(zf.read(prefix + "validation.json"))
        assert report["percentages"] == list(PERCENTAGES)
        for name, original in raw.items():
            if not name.startswith("assets/Text/"):
                continue
            old = parse_text_bytes(original, Path(name))
            new = parse_text_bytes(zf.read(prefix + name), Path(name))
            assert new.header == old.header
            assert new.footer == old.footer
            assert len(new.entries) == len(old.entries)
            assert new.entries[40] == fix.DESCRIPTION
            assert [i for i, pair in enumerate(zip(old.entries, new.entries, strict=True))
                    if pair[0] != pair[1]] == [40]
