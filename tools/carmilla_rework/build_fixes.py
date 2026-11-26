"""Rebuild the supplied 0.4.2 package into a data-only 0.4.3 candidate.

This is repository-side authoring tooling, never a script installed by the mod.
The exact reviewed input is required. No game, save, or original input is written.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import itertools
import json
import math
import struct
import sys
import tomllib
import zipfile
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

# Direct execution outside the checkout needs the repository bootstrap above.
from rsmm.engine import (  # noqa: E402
    cooked,
    entity_check,
    entity_fields,
    entity_graph,
    entity_parts,
    text_patches,
)
from rsmm.engine.entity_graph_edit import EntityFile  # noqa: E402
from rsmm.engine.talent_writer import PERSISTENT, TalentWriter, link_to  # noqa: E402
from rsmm.sdk import archive  # noqa: E402

VERSION = "0.4.3"
ENTITY_DIR = "assets/EntitySettings/Heroes/Hero_Carmilla/"
BASE = ENTITY_DIR + "Hero_Carmilla.entity.ot.EntitySettingsResource.gen"
UPDATE = ENTITY_DIR + "Hero_Carmilla_Update6.entity.ot.EntitySettingsResource.gen"
EXPECTED = ROOT / "docs/carmilla-workbench/package-hashes.json"
RUSH = "Skill Attack Special Rush"
FLAG = "State Skill Attack Special Rush Flag"
RESET = "Event Skill Attack Special Rush Reset"
DAMAGE = "Skill Attack Special Rush Damage"
SELECTOR = "Dash Ability Clip Selector"
CHILD = "Child State Onslaught Dash"
RESERVE_OWNER = "Skill Passive Blood Reserve Rebuilt"
RESERVE_OFF = "Event Blood Reserve Attack Speed Deactivate"
DESCRIPTION = (
    "After #SPECIAL@, the next #DASH@ within 3 seconds makes {0} rush forward, "
    "dealing &{1}%~ of #SPECIAL@'s base bite damage. "
    "Does not apply bite talent effects."
)


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ValueError(message)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def validate_percentages(values) -> tuple[float, ...]:
    values = tuple(float(v) for v in values)
    require(len(values) == 4, "Give four percentages: Common, Rare, Epic, Legendary.")
    require(all(math.isfinite(v) and 0 < v <= 100 for v in values),
            "Damage percentages must be finite and above 0, at most 100.")
    require(list(values) == sorted(values), "Rarity percentages must not decrease.")
    return values


def read_source(source: Path) -> dict[str, bytes]:
    source = source.resolve(strict=True)
    expected = json.loads(EXPECTED.read_text())
    require(source.is_dir(), "Source must be the reviewed mod directory.")
    paths = [p for p in source.rglob("*") if p.is_file() or p.is_symlink()]
    require(not any(p.is_symlink() for p in paths), "Source must not contain symlinks.")
    require({p.relative_to(source).as_posix() for p in paths} == set(expected),
            "Source file list differs from the reviewed 0.4.2 package.")
    data = {name: (source / name).read_bytes() for name in expected}
    for name, digest in expected.items():
        require(sha256(data[name]) == digest, f"Source hash mismatch: {name}")
    return data


def field(ef: EntityFile, name: str, key: str):
    return next(f for f in entity_fields.fields(ef.component(name)) if f.name == key)


def tokens_in(ef: EntityFile, name: str, key: str):
    c = ef.component(name)
    f = field(ef, name, key)
    return entity_graph.tokens(entity_graph.Component(
        0, c.cls, "", "", b"", None, body=c.body[f.offset:f.offset + f.size],
        classes=c.classes,
    ))


def ref_names(ef: EntityFile, name: str, key: str) -> list[str]:
    return [t.text.rsplit("\\", 1)[-1] for t in tokens_in(ef, name, key)
            if t.kind == "ref" and t.text != "(none)"]


def remove_reference(ef: EntityFile, owner: str, key: str, target: str) -> None:
    names = ref_names(ef, owner, key)
    require(names.count(target) == 1, f"Expected exactly one {owner}.{key} → {target}")
    ef.remove_ref(owner, key, names.index(target))


def prioritize_rush(ef: EntityFile) -> None:
    """Move complete serialized selector entries, preserving their accessors.

    The editor exposes insertion but not moving external entries. These spans
    come from the decoded field layout, not baked binary offsets. No entry,
    object pointer, condition, or count changes; only priority changes.
    """
    c = ef.component(SELECTOR)
    entries = [f for f in entity_fields.fields(c)
               if f.cls == "oCEntityCpntSelectorEntrySettings"]
    require(len(entries) in (4, 5), "Unexpected dash selector shape.")
    names = [ref_names(ef, SELECTOR, f.name) for f in entries]
    rush = next(i for i, refs in enumerate(names) if FLAG in refs)
    first = 1 if "Skill Dash Taunt Anim Clip" in names[0] else 0
    require(rush == first + 2, "Unexpected original rush priority.")
    order = list(range(len(entries)))
    order.insert(first, order.pop(rush))
    original = bytes(ef.objects[c.index - 1])
    body_at = len(original) - len(c.body)
    start = body_at + entries[0].offset
    end = body_at + entries[-1].offset + entries[-1].size
    replacement = b"".join(c.body[entries[i].offset:entries[i].offset + entries[i].size]
                            for i in order)
    require(len(replacement) == end - start, "Selector entries are not contiguous.")
    ef.objects[c.index - 1][start:end] = replacement


def patch_entities(raw: dict[str, bytes], percentages) -> tuple[dict[str, bytes], dict]:
    percentages = validate_percentages(percentages)
    base = EntityFile(raw[BASE], "Hero_Carmilla")
    update = EntityFile(raw[UPDATE], "Hero_Carmilla_Update6")
    require(base.to_bytes() == raw[BASE] and update.to_bytes() == raw[UPDATE],
            "Input failed byte-identical round trip.")

    # Retain ownership of the five serialized debuff records, but make each
    # activation switch literally false. Deleting their pointers would orphan
    # objects. This changes only this rush's private copies, never the bite.
    require(field(base, DAMAGE, "bytes_36").size == 24, "Expected five copied bite effects.")
    for index in range(5):
        base.switch_off_subobject(DAMAGE, "bytes_36", index)
    # Visual/audio feedback is safe; bite hit/kill flags and ordinary ATTACK
    # blood-gain/flag callbacks are not part of this standalone damage hit.
    impact = "Event Skill Attack Special Rush Character Impact"
    remove_reference(base, impact, "activates", "Event On Basic Attack Character Impact Generic")
    base.set_ref(DAMAGE, "ref_32", impact)
    base.set_ref(DAMAGE, "ref_33", None)

    for index, percent in enumerate(reversed(percentages)):
        base.set_value("Skill Attack Special Rush Damage Selector", f"entries[{index}][1]",
                       percent / 100)
    # The existing operation is exactly base-bite multiplier × rarity fraction;
    # keep the SPECIAL damage category and normal engine damage calculation.
    prioritize_rush(base)
    prioritize_rush(update)
    remove_reference(base, "State Ultimate 2 Basic Attack", "while_active", RESET)
    remove_reference(base, "Child State Dash Ability", "on_enter?", RESET)
    writer = TalentWriter(base, "carmilla-rework-0.4.3", "Skill Attack Special Rush")
    writer.state(CHILD, activates=[link_to(base, "Skill Attack Last Combo Move Tester"),
                                  link_to(base, RESET)], flags=PERSISTENT)
    base.set_ref("Skill Attack Special Rush Clip", "ref_11", CHILD)
    # Reset only once the selected rush starts, not during selector evaluation
    # or an ordinary/taunt dash. Dropping talent ownership also clears readiness.
    base.add_ref(RUSH, "disables_while_active?", RESET)
    # This field is the SDK-confirmed exit-event list despite its old label.
    base.add_ref(RESERVE_OWNER, "disables_while_active?", RESERVE_OFF)
    result = {BASE: base.to_bytes(), UPDATE: update.to_bytes()}
    report = verify_entities(result, raw, percentages)
    return result, report


def choose_clip(ef: EntityFile, active: set[str]) -> str:
    """Evaluate the published ordered-selector convention for structural tests."""
    for entry in entity_fields.fields(ef.component(SELECTOR)):
        if entry.cls != "oCEntityCpntSelectorEntrySettings":
            continue
        refs = ref_names(ef, SELECTOR, entry.name)
        if len(refs) == 1 or refs[1] in active:
            return refs[0]
    raise ValueError("Dash selector has no default.")


def verify_entities(result, original, percentages) -> dict:
    base = EntityFile(result[BASE], "Hero_Carmilla")
    old = EntityFile(original[BASE], "Hero_Carmilla")
    update = EntityFile(result[UPDATE], "Hero_Carmilla_Update6")
    for name, ef in [(BASE, base), (UPDATE, update)]:
        require(ef.to_bytes() == result[name], "Output round trip changed bytes.")
    owned, ambiguous = base.pointers()
    require(set(ambiguous) <= set(old.pointers()[1]), "New ambiguous object ownership.")
    effect_ids = struct.unpack_from("<5I", base.component(DAMAGE).body,
                                   field(base, DAMAGE, "bytes_36").offset + 4)
    for oid in effect_ids:
        require(owned[oid].owner == base.component(DAMAGE).index - 1,
                "Damage effect ownership changed.")
        payload = bytes(base.objects[oid])
        marker = cooked.MARK_BEGIN + struct.pack(
            "<I", [c.name for c in base.cf.classes].index(entity_parts.VALUE_PICKER))
        pos = payload.index(marker)
        switch = entity_parts._num(payload, pos)
        require(switch.type == entity_parts.BOOL and switch.number() == 0
                and switch.source is None and not switch.glob, "An inherited effect is enabled.")
    for name in ["Secondary Ability Attack Damage", "Skill Dash Blood Damage",
                 "State Dash Blood Active", "Skill Dash Blood Active Tester"]:
        require(base.component(name).body == old.component(name).body,
                f"Unintended change to {name}")
    impact = "Event Skill Attack Special Rush Character Impact"
    require(ref_names(base, DAMAGE, "ref_32") == [impact],
            "Rush hit callback is not isolated.")
    require(not ref_names(base, DAMAGE, "ref_33"), "Bite kill callback remains.")
    require(len(ref_names(base, impact, "activates")) == 3,
            "Rush hit event should contain only its three FX/audio entries.")
    require(ref_names(base, "Skill Attack Special Rush Damage Multiplier Operation", "operations")
            == ["Secondary Ability Damage Multiplier", "Skill Attack Special Rush Damage Selector"],
            "Damage does not use exactly the base bite and rarity operands.")
    require(field(base, DAMAGE, "value_35").text == "int 2", "SPECIAL damage category changed.")
    require(field(base, "Skill Attack Special Rush Timer", "duration").text == "f32 3",
            "Readiness duration changed.")
    for index, percent in enumerate(reversed(percentages)):
        f = field(base, "Skill Attack Special Rush Damage Selector", "entries").items[index]
        # Inspect each entry's own literals, not the combined selector summary.
        c = base.component("Skill Attack Special Rush Damage Selector")
        part = entity_graph.Component(0, c.cls, "", "", b"", None,
                                      body=c.body[f.offset:f.offset+f.size], classes=c.classes)
        values = [t for t in entity_graph.tokens(part) if t.kind == "value"]
        require(math.isclose(float(values[-1].text.split()[1]), percent / 100, abs_tol=1e-6),
                "Wrong rarity damage fraction.")
    for attack in ["State Basic Attack", "State Ultimate 2 Basic Attack"]:
        require(RESET not in ref_names(base, attack, "while_active"), "ATTACK still consumes rush.")
    require(ref_names(base, "Skill Attack Special Rush Clip", "ref_11") == [CHILD],
            "Rush start state is not attached to the clip.")
    require(RESET in ref_names(base, CHILD, "activates"), "Rush start does not consume readiness.")
    require(not ref_names(base, "Child State Dash Ability", "on_enter?"),
            "Generic dash resets rush.")
    require(RESERVE_OFF in ref_names(base, RESERVE_OWNER, "disables_while_active?"),
            "Blood Reserve teardown is missing.")
    cases = []
    for label, ef in [("Base", base), ("Update6", update)]:
        for armed, winged, puncture in itertools.product([False, True], repeat=3):
            active = {n for n, yes in [(FLAG, armed), ("State Trait Ability Active", winged),
                                      ("Skill Dash Blood", puncture)] if yes}
            selected = choose_clip(ef, active)
            want = ("Skill Attack Special Rush Clip" if armed else
                    "Skill Dash Blood Clip Selector" if puncture else
                    "Dash Wings Ability Clip" if winged else "Dash Ability Clip")
            require(selected == want, f"Wrong dash branch: {label}, {active}")
            cases.append({"layer": label, "armed": armed, "winged": winged,
                          "puncture": puncture, "selected": selected})
    # Existing Base neutral-dash taunt keeps priority; Update6 has its separate controller.
    require(choose_clip(base, {FLAG, "Skill Dash Taunt Activation Condition"})
            == "Skill Dash Taunt Anim Clip", "Neutral taunt was displaced.")
    issues = {}
    def reader(ref):
        return result.get("assets/" + entity_check.entity_rel(ref))
    for name in (BASE, UPDATE):
        found = entity_check.check(result[name], original[name], name=name, read=reader)
        issues[name] = [asdict(issue) for issue in found]
        require(not entity_check.errors(found),
                "New structural errors: " + "; ".join(map(str, found)))
    return {"round_trip": "passed", "disabled_bite_effects": len(effect_ids),
            "dash_selection_cases": cases, "delta_entity_check": issues,
            "blood_reserve_exit_cleanup": True, "gameplay_tested": False,
            "scope": "Delta checks against modified 0.4.2; missing inherited assets remain."}


def build(source: Path, output_zip: Path, percentages) -> dict:
    percentages = validate_percentages(percentages)
    source = source.resolve(strict=True)
    output_zip = output_zip.expanduser().resolve()
    require(output_zip.suffix.lower() == ".zip", "Output must be a ZIP file.")
    require(not output_zip.exists(), "Output already exists; use a new filename.")
    require(not output_zip.is_relative_to(source), "Output must be outside the input directory.")
    require(output_zip.parent.is_dir(), "Output parent must already exist.")
    data = read_source(source)
    before = {name: sha256(value) for name, value in data.items()}
    patched, report = patch_entities(data, percentages)
    data.update(patched)
    manifest = data["manifest.toml"].decode().replace('version           = "0.4.2"',
                                                    f'version           = "{VERSION}"')
    old_description = tomllib.loads(manifest)["content"][1]["description"]
    manifest = manifest.replace(old_description, DESCRIPTION)
    require(tomllib.loads(manifest)["mod"]["version"] == VERSION, "Version stamp failed.")
    data["manifest.toml"] = manifest.encode()
    text_changes = {}
    for name, raw in list(data.items()):
        if not name.startswith("assets/Text/"):
            continue
        bank = text_patches.parse_text_bytes(raw, Path(name))
        require(bank.entries.count(old_description) == 1, "Unexpected Onslaught text layout.")
        row = bank.entries.index(old_description)
        bank.entries[row] = DESCRIPTION
        data[name] = text_patches.write_text_file(bank)
        text_changes[name] = [row]
    curve = "/".join(f"{v:g}" for v in percentages)
    data["README.md"] = (ROOT / "tools/carmilla_rework/package-readme.md").read_text().replace(
        "{{PERCENTAGES}}", curve).encode()
    report.update(version=VERSION, percentages=list(percentages), source_sha256=before,
                  text_changes=text_changes, payload_sha256={n: sha256(b) for n, b in data.items()})
    data["validation.json"] = (json.dumps(report, indent=2) + "\n").encode()
    blocked, overlays = archive.classify_members("carmilla-rework/" + name for name in data)
    require(not blocked and not overlays, f"Unexpected archive members: {blocked + overlays}")
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, raw in sorted(data.items()):
            info = zipfile.ZipInfo("carmilla-rework/" + name, (2026, 11, 26, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            zf.writestr(info, raw)
    with zipfile.ZipFile(io.BytesIO(stream.getvalue())) as zf:
        require(zf.testzip() is None, "ZIP integrity check failed.")
        require(archive.require_single_top_dir(zf) == "carmilla-rework", "Wrong mod root.")
        archive.scan_dangerous(zf, "Carmilla Rework")
        archive.check_limits(zf, "Carmilla Rework")
    require({n: sha256(b) for n, b in read_source(source).items()} == before,
            "Source changed during build.")
    with output_zip.open("xb") as fh:
        fh.write(stream.getvalue())
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--percent", type=float, nargs=4, required=True,
                        metavar=("COMMON", "RARE", "EPIC", "LEGENDARY"))
    args = parser.parse_args(argv)
    try:
        report = build(args.source, args.output, args.percent)
    except (ValueError, OSError, KeyError) as exc:
        parser.exit(1, f"Build stopped: {exc}\n")
    print(json.dumps({"package": str(args.output), "version": VERSION,
                      "percentages": report["percentages"], "gameplay_tested": False}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
