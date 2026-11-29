"""Revise the published 0.4.11 archive; repository tooling, never shipped in a mod.

Restores the retained vanilla Blood Reserve graph and applies approved Crimson.
Input is hash-pinned because the other machine's builder is not in this checkout.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import struct
import tempfile
import zipfile
from pathlib import Path

from rsmm.engine import cooked, entity_fields, entity_graph
from rsmm.engine.entity_graph_edit import EntityFile
from rsmm.engine.text_patches import parse_text_bytes, write_text_file
from rsmm.sdk.archive import safe_extract

SOURCE_SHA256 = "9ac177ea80654192afe4eee048885a78a2eac8a223dc04b7f06765297e666c7e"
PREFIX = "carmilla-rework/"
BASE = (
    PREFIX
    + "assets/EntitySettings/Heroes/Hero_Carmilla/"
    "Hero_Carmilla.entity.ot.EntitySettingsResource.gen"
)
UI = (
    PREFIX
    + "assets/EntitySettings/GameUis/Common_Ui/"
    "Life_Bar_Hero_Carmilla.entity.ot.EntitySettingsResource.gen"
)
MAT = PREFIX + "assets/FX/Materials/UIFX_Carmilla_Onslaught_Glow.mat.ot.Material.gen"
CRIMSON = {"base": "#B00924", "highlight": "#E32636", "low": "#650719"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def rgba(key):
    h = CRIMSON[key].lstrip("#")
    return (*(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)), 1.0)


def field(e, name, key):
    return next(f for f in entity_fields.fields(e.component(name)) if f.name == key)


def changed_objects(before, after):
    a, b = cooked.parse(before), cooked.parse(after)
    require(
        a.classes == b.classes and len(a.sections) == len(b.sections), "Container layout changed"
    )
    return {
        i
        for i, (x, y) in enumerate(zip(a.sections, b.sections, strict=True))
        if x.payload != y.payload
    }


def reserve(data):
    e = EntityFile(data)
    require(e.to_bytes() == data, "Base input does not round-trip")
    controller = "Skill Controller Passive Blood Reserve"
    native = "Skill Passive Blood Reserve"
    selector = native + " Extra Multiplier Selector"
    desc = "Skill String Desc Passive Blood Reserve"
    rebuilt = native + " Rebuilt"
    speed_state = "State Blood Reserve Attack Speed Above Half"
    modifier = native + " Added 058e0a5c Modifier"
    require(field(e, controller, "ref_3").text.endswith(rebuilt), "Unexpected Reserve controller")
    tiers = field(e, selector, "entries").items
    require(
        all(f"f32 {v}" in f.text for f, v in zip(tiers, (0.35, 0.3, 0.25, 0.2), strict=True))
        and len(tiers) == 4,
        "Native capacity tiers differ",
    )
    require(field(e, modifier, "modifier_id").text == "72199646", "Not the movement modifier")
    e.set_ref(controller, "ref_3", native)
    e.set_ref(desc, "obj_4[0]", selector)
    # Leave obsolete objects in place to preserve every unrelated index/GUID.
    for state in (rebuilt, speed_state):
        require(len(field(e, state, "while_active").items) == 1, "Unexpected speed state")
        e.remove_ref(state, "while_active", 0)
    e.set_value(modifier, "amount", 0.0)  # SDK also removes the sourced picker.
    result = e.to_bytes()
    expected = {e.component(n).index for n in (controller, desc, rebuilt, speed_state, modifier)}
    require(changed_objects(data, result) == expected, "Unexpected base-entity edits")
    check = EntityFile(result)
    require(check.to_bytes() == result, "Revised base does not round-trip")
    require(
        field(check, controller, "ref_3").text.endswith("\\" + native),
        "Native ownership not restored",
    )
    require(
        field(check, desc, "obj_4").text.endswith(selector), "Tooltip is not reading native rarity"
    )
    require(field(check, modifier, "amount").text == "f32 0", "Speed modifier still sourced")
    for state in (rebuilt, speed_state):
        require(not field(check, state, "while_active").items, "Speed activation remains")
    # All native capacity math (including owned nodes) and HUD inputs are byte-identical.
    return result


def material(data):
    cf = cooked.parse(data)
    require(cooked.emit(cf) == data, "Material input does not round-trip")
    changed = set()
    for i, section in enumerate(cf.sections):
        p = bytearray(section.payload)
        if len(p) < 12:
            continue
        ci = struct.unpack_from("<I", p)[0]
        if ci >= len(cf.classes) or cf.classes[ci].name != "oCVec4ShaderParam":
            continue
        n = struct.unpack_from("<I", p, 8)[0]
        name = bytes(p[12 : 12 + n]).decode("ascii")
        if name not in ("u_color", "u_color_b"):
            continue
        old = struct.unpack_from("<4f", p, 16 + n)
        expected = (
            (1, 1 / 255, 0.28516721725463867, 1)
            if name == "u_color"
            else (1, 93 / 255, 196 / 255, 1)
        )
        require(
            all(abs(x - y) < 1e-6 for x, y in zip(old, expected, strict=True)),
            "Material palette changed upstream",
        )
        struct.pack_into("<4f", p, 16 + n, *rgba("base" if name == "u_color" else "highlight"))
        section.payload = bytes(p)
        changed.add(i)
    result = cooked.emit(cf)
    require(
        changed == {1, 7} and changed_objects(data, result) == changed,
        "Unexpected material changes",
    )
    require(cooked.emit(cooked.parse(result)) == result, "Material output round-trip")
    return result


def icon(data):
    e = EntityFile(data)
    require(e.to_bytes() == data, "UI input does not round-trip")
    name, selector = "Onslaught Icon Color Anim", "Dash Icon Color Selector"
    c = e.component(name)
    f = field(e, name, "bytes_1")
    ramp = bytearray(c.body[f.offset : f.offset + f.size])
    require(
        f.size == 125 and struct.unpack_from("<IffI", ramp, 8) == (0, 0, 1, 5),
        "Unexpected color ramp",
    )
    for i, key in enumerate(("highlight", "base", "low", "base", "highlight")):
        struct.pack_into("<4f", ramp, 28 + 20 * i, *rgba(key))
    e.set_value(name, "bytes_1", ramp.hex())
    # Nested literal edit preserves the animation reference and its accessor.
    e.set_value(selector, "entries[0][1]", rgba("base"))
    result = e.to_bytes()
    require(
        changed_objects(data, result) == {c.index, e.component(selector).index},
        "Unexpected UI edits",
    )
    old, new = EntityFile(data), EntityFile(result)
    for n in (name, selector):
        require(
            [(t.kind, t.text) for t in entity_graph.tokens(old.component(n)) if t.kind == "ref"]
            == [(t.kind, t.text) for t in entity_graph.tokens(new.component(n)) if t.kind == "ref"],
            "UI references changed",
        )
    require(
        field(old, selector, "entries").items[1].text
        == field(new, selector, "entries").items[1].text,
        "Inactive icon changed",
    )
    require(new.to_bytes() == result, "Revised UI does not round-trip")
    return result


def revise(source: Path, output: Path):
    require(sha(source.read_bytes()) == SOURCE_SHA256, "Expected the original published 0.4.11 ZIP")
    require(not output.exists(), f"Refusing to overwrite {output}")
    with zipfile.ZipFile(source) as z:
        entries = z.infolist()
        require(len({i.filename for i in entries}) == len(entries), "Duplicate ZIP members")
        original = {i.filename: z.read(i) for i in entries}
        # Use the SDK's traversal/symlink checks before consuming an archive.
        with tempfile.TemporaryDirectory(prefix="carmilla-input-") as tmp:
            safe_extract(z, Path(tmp))
    updated = dict(original)
    updated[BASE] = reserve(original[BASE])
    updated[MAT] = material(original[MAT])
    updated[UI] = icon(original[UI])
    banks = [n for n in original if "/Text/Hero_Carmilla_Common~GAM.xls.LocalText.gen.Lang" in n]
    require(len(banks) == 13, "Expected 13 language banks")
    for n in banks:
        tf = parse_text_bytes(original[n], Path(n))
        require(write_text_file(tf) == original[n], "Text input does not round-trip")
        require(
            tf.entries[18]
            == "While $BLOOD* is above 50% of maximum, #MOVE SPEED@ increases by &+{0}%~.",
            "Unexpected Reserve text",
        )
        before = list(tf.entries)
        tf.entries[18] = "• Increase maximum $BLOOD* reserve by &{0}%~"
        updated[n] = write_text_file(tf)
        after = parse_text_bytes(updated[n], Path(n))
        require(
            [i for i, (a, b) in enumerate(zip(before, after.entries, strict=True)) if a != b]
            == [18],
            "Unexpected text changes",
        )
    notes_key = PREFIX + "PATCH-NOTES.md"
    notes = original[notes_key].decode().replace("\r\n", "\n")
    old = (
        "- **Blood Reserve** replaces the maximum BLOOD bonus with "
        "+10/15/20/25% MOVE SPEED while BLOOD is above 50% of maximum.\n"
    )
    require(notes.count(old) == 1, "Unexpected patch notes")
    notes = notes.replace(old, "")
    notes += (
        "\n## 0.4.11 revision · 28 November 2026\n\n"
        "- **Onslaught:** Armed DASH glow and icon now use Crimson (#B00924 / #E32636 / #650719).\n"
        "- **Blood Reserve:** Restored vanilla +20/25/30/35% maximum BLOOD; "
        "movement-speed bonus removed.\n"
        "- **Blood Rage:** Quest progression, completion and BLEED reward confirmed correct "
        "by the mod author. Gameplay unchanged in this revision.\n\n"
        "Crimson and the capacity restoration passed package checks; this revised archive "
        "has not received a separate in-game playtest.\n"
    )
    updated[notes_key] = notes.encode()
    vk = PREFIX + "validation.json"
    validation = json.loads(original[vk])
    validation.update(
        {
            "revision": "2026-11-28-crimson-vanilla-reserve",
            "source_zip_sha256": SOURCE_SHA256,
            "blood_rage_player_confirmed": True,
            "blood_rage_confirmation_date": "2026-11-28",
            "blood_reserve_native_graph_restored": True,
            "blood_reserve_capacity_percent": [20, 25, 30, 35],
            "blood_reserve_speed_branch_disabled": True,
            "onslaught_palette": CRIMSON,
            "onslaught_material_and_icon_recolored": True,
            "revision_live_playtest": False,
            "blood_rage_gameplay_unchanged": True,
        }
    )
    updated[vk] = (json.dumps(validation, indent=2) + "\n").encode()
    allowed = {BASE, MAT, UI, notes_key, vk, *banks}
    changed = {n for n in original if original[n] != updated[n]}
    require(changed == allowed, "Archive diff escaped revision scope")
    with tempfile.TemporaryDirectory(prefix="carmilla-revision-") as tmp:
        candidate = Path(tmp) / output.name
        with zipfile.ZipFile(
            candidate, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9
        ) as z:
            for i in entries:
                z.writestr(i, updated[i.filename])
        with zipfile.ZipFile(candidate) as z:
            require(z.testzip() is None, "Corrupt ZIP")
            require({n: z.read(n) for n in z.namelist()} == updated, "ZIP content differs")
            root = Path(tmp) / "lint"
            safe_extract(z, root)
        from rsmm.cli.lint import lint_one

        errors, warnings = lint_one(root / "carmilla-rework")
        require(errors == 0, f"rsmm lint: {errors} errors")
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_bytes(candidate.read_bytes())
    report = {
        "revision": validation["revision"],
        "version": "0.4.11",
        "sourceSha256": SOURCE_SHA256,
        "zipSha256": sha(output.read_bytes()),
        "lint": {"errors": errors, "warnings": warnings},
        "changedMembers": sorted(changed),
        "unchangedMembers": sorted(set(original) - changed),
        "assetSha256": {
            n.removeprefix(PREFIX): sha(updated[n])
            for n in sorted(updated)
            if n.startswith(PREFIX + "assets/")
        },
        "checks": validation,
    }
    output.with_suffix(".checks.json").write_text(json.dumps(report, indent=2) + "\n")
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("output", type=Path)
    args = ap.parse_args()
    print(json.dumps(revise(args.source, args.output), indent=2))


if __name__ == "__main__":
    main()
