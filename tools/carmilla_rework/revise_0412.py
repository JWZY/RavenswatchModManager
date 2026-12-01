"""Build the next Carmilla candidate from the reviewed, revised 0.4.11 ZIP.

Repository authoring tool only; never shipped inside the mod. The source is
hash-pinned because the original release builder lives on another machine.
"""

from __future__ import annotations

import argparse
import json
import tempfile
import tomllib
import zipfile
from pathlib import Path

from rsmm.engine import entity_check, entity_graph
from rsmm.engine import entity_parts as P
from rsmm.engine.entity_graph_edit import EntityFile
from rsmm.engine.talent_writer import TalentWriter, link_to
from rsmm.engine.text_patches import parse_text_bytes, write_text_file
from rsmm.sdk.archive import safe_extract

from . import native_hooks
from . import resource_rework as resources
from .revise_0411 import BASE, PREFIX, field, require, sha

SOURCE_SHA256 = "386d67fc8df436c3446f1a12bb5f4ead72c77308e6d1645c2f8c461f5caf7b1e"
VERSION = "0.4.12"
UPDATE = BASE.replace("Hero_Carmilla.entity.ot", "Hero_Carmilla_Update6.entity.ot")
ORB = BASE.replace("Hero_Carmilla.entity.ot", "Hero_Carmilla_Power_Orb.entity.ot")
SEED = f"carmilla-rework-{VERSION}"
CRUEL_FLAG = "State Skill Attack Last Combo Move Flag"
CRUEL_AMOUNT = "Skill Attack Last Combo Move Damage Selector"
MP_EVENT = "Event Skill Ultimate 2 Add Zone Attack Active Combo Zone"
MP_DAMAGE = "Ultimate 2 Ability Damage"
MP_GATE = "Cruel Strike Bonus Outside Mass Punishment"
MP_SHORTCUT = "Skill Ultimate 2 Add Zone Attack Combo Start Selector"
BOILING_OWNED = "Skill Passive Life Use Regen"
BOILING_PROC = "Event Skill Passive Life Use Regen Proc"
BOILING_GATE = "Boiling Blood From Paid Life Tap"
LIFE_TAP_PAID = "Event Skill Trait Life Tap Active"
ONSLAUGHT_TIMER = "Skill Attack Special Rush Timer"
ONSLAUGHT_WINDOW_SECONDS = 6.0
FINISHER_RATIO = "Basic Attack Damage Finisher Multiplier Ratio Value"
FINISHER_BLOOD = "Blood Gain Basic Attack Finisher"
ATTACK_STAGGER = "Basic Attack Stagger Selector Default"


def changes_from_base_game(*, boiling: bool = True) -> str:
    lines = [
        "- **Tearing:** ATTACK finisher damage, BLOOD generation and stagger increased by "
        "**25%**, to **30 damage / 5 BLOOD / 10 stagger** from **24 / 4 / 8** (base values).",
        "- **Impalement:** No longer consumes BLOOD in **Winged Form**.",
        "- **Life Tap:** Activation animation removed.",
        "- **Seductive Provocation:** Can now affect **bosses**.",
        "- **Onslaught:** After SPECIAL, the next **DASH** within **6 seconds** triggers "
        "the rush, dealing **30/40/50/60%** of SPECIAL’s base bite damage and **15 stagger** "
        "at every rarity, without copying bite effects or applying the former hit-stun.",
        "- **Blood Reserve:** Maximum BLOOD and BLOOD generation increased by "
        "**20/30/40/50%**.",
        "- **(New Behavior) Blood Rage:** On quest completion, POWER’s orb hits and "
        "explosions apply **40/50/60/70%** of each hit’s damage as **BLEED over 5 seconds**.",
        "- **(New Behavior) Puncture:** Each kill grants Carmilla **7/10/13/16 BLOOD**.",
        "- **Mass Punishment:** No longer gains Cruel Strike’s damage bonus; "
        "the combo-finisher shortcut is retained.",
    ]
    lines.append("- **Boiling Blood:** Replenishes expired REGENERATION while "
                 "continuing to sacrifice Health for an ability.")
    if boiling:
        lines.append("- **Boiling Blood:** Paying health with Life Tap also triggers "
                     "its existing regeneration.")
    return "### Changes from base game\n\n" + "\n".join(lines) + "\n"


def subcomponent(e: EntityFile, oid: int):
    return entity_graph.Component(
        oid + 1, e._class(oid), "", "", b"", None,
        body=bytes(e.objects[oid]), classes=[c.name for c in e.cf.classes],
    )


def cruel_debuff(e: EntityFile) -> int:
    """Locate the owned modifier by its amount reference, never a baked index."""
    found = [
        i for i in e.subtree({e.component(MP_DAMAGE).index - 1})
        if e._class(i) == "oCDtDamageDebuffSettings"
        and any(t.kind == "ref" and t.text.endswith("\\" + CRUEL_AMOUNT)
                for t in entity_graph.tokens(subcomponent(e, i)))
    ]
    require(len(found) == 1, "Expected exactly one Cruel Strike modifier on Blood Lash")
    return found[0]


def changed_existing(before: EntityFile, after: EntityFile) -> set[int]:
    require(before.cf.classes == after.cf.classes, "Unexpected class-table change")
    require(len(after.objects) >= len(before.objects), "Existing objects removed")
    return {i for i, obj in enumerate(before.objects) if obj != after.objects[i]}


def patch_mass_punishment(e: EntityFile) -> int:
    """Exclude only MP from Cruel's bonus on the shared Blood Lash damage path.

    MP's own multiplier already reads MP_EVENT. Reusing that discriminator keeps
    the exception aligned with damage evaluation without a separate timer/flag.
    The combo-start selector and all attack effects remain exactly as shipped.
    """
    oid = cruel_debuff(e)
    before = bytes(e.objects[oid])
    switch = P._num(before, 4)
    end = 4 + len(P.num_bytes(switch, e._class_index))
    require(switch.source == link_to(e, CRUEL_FLAG) and switch.key == 0x0FD2832A,
            "Unexpected native Cruel Strike condition")
    w = TalentWriter(e, SEED, "Skill Ultimate 2 Add Zone Attack")
    w.gate(MP_GATE, on=link_to(e, CRUEL_FLAG), off=link_to(e, MP_EVENT), then=P.Link())
    e.set_flags(MP_GATE, 0x101)  # Pure predicate, not an event activated elsewhere.
    require(e.swap_refs(MP_DAMAGE, e.component(CRUEL_FLAG).guid, MP_GATE,
                        subobjects=True, cross_kind=True) == 1,
            "Cruel exclusion must change one shared-damage reference")
    after = bytes(e.objects[oid])
    edited = P._num(after, 4)
    edited_end = 4 + len(P.num_bytes(edited, e._class_index))
    require(edited.source == link_to(e, MP_GATE) and edited.key == 0x103B05AF,
            "Damage condition needs the tester's boolean accessor")
    require(before[end:] == after[edited_end:], "Cruel damage/effects changed")
    return oid


def patch_boiling(base: EntityFile, update: EntityFile):
    """Add an owned, one-shot gate at Life Tap's successful-payment event.

    Ordinary and during-POWER activation already converge here. Reuse the native
    regeneration event, including its FX and normal refresh rules. Refused input
    never reaches this event. Update6 overrides the base event, so wire both.
    """
    w = TalentWriter(base, SEED, "Skill Passive Life Use Regen")
    w.gate(BOILING_GATE, on=link_to(base, BOILING_OWNED),
           off=link_to(base, BOILING_PROC), then=link_to(base, BOILING_PROC))
    gate = link_to(base, BOILING_GATE)
    base.add_ref(LIFE_TAP_PAID, "activates", BOILING_GATE)
    update.add_external_ref(LIFE_TAP_PAID, "activates", gate.guid, gate.path)


def patch_onslaught_window(base: EntityFile) -> int:
    """Extend the existing armed-state timer; preserve reset/consume and UI wiring."""
    timer = P.decode(base.component(ONSLAUGHT_TIMER))
    require(timer["duration"] == P.Num.f32(3.0), "Unexpected Onslaught arming duration")
    require(timer["state"] == link_to(base, "State Skill Attack Special Rush Flag"),
            "Onslaught timer must own the existing armed flag")
    base.set_value(ONSLAUGHT_TIMER, "duration", ONSLAUGHT_WINDOW_SECONDS)
    return base.component(ONSLAUGHT_TIMER).index - 1


def patch_claw_finisher(base: EntityFile) -> set[int]:
    """Buff only the normal claw finisher; native arithmetic also updates its card.

    The damage value is an EXTRA ratio: +300% means 4x, so a 25% increase
    requires +400% (5x), not +375%. Blood Lash/MP use separate components.
    """
    require(P.decode(base.component(FINISHER_RATIO))["value"] == P.Num.f32(3, unit=2),
            "Unexpected claw finisher damage ratio")
    require(P.decode(base.component(FINISHER_BLOOD))["value"] == P.Num.int(4),
            "Unexpected claw finisher BLOOD gain")
    entries = field(base, ATTACK_STAGGER, "entries").items
    require(len(entries) == 3 and entries[0].text ==
            "bool False  f32 8  <- [State] Hero_Carmilla"
            "\\Ability Basic\\State Basic Attack Finisher",
            "Unexpected claw finisher stagger branch")
    base.set_value(FINISHER_RATIO, "value", 4.0)
    base.set_value(FINISHER_BLOOD, "value", 5)
    base.set_value(ATTACK_STAGGER, "entries[0][1]", 10.0)
    return {base.component(n).index - 1 for n in (FINISHER_RATIO, FINISHER_BLOOD, ATTACK_STAGGER)}


def patch_entities(original: dict[str, bytes], *, boiling: bool = True):
    before = {key: EntityFile(original[key]) for key in (BASE, UPDATE, ORB)}
    for key, e in before.items():
        require(e.to_bytes() == original[key], f"Input does not round-trip: {key}")
    base, update, orb = (EntityFile(original[key]) for key in (BASE, UPDATE, ORB))
    oid = patch_mass_punishment(base)
    allowed_base, allowed_update = {oid, patch_onslaught_window(base)}, set()
    allowed_base |= patch_claw_finisher(base)
    puncture = resources.patch_puncture(base, orb)
    allowed_base |= puncture["base"] | resources.patch_reserve(base, update)
    allowed_base |= native_hooks.patch_power_life_tap(base)
    allowed_base |= native_hooks.patch_boiling_refresh(base)
    if boiling:
        patch_boiling(base, update)
        allowed_base.add(base.component(LIFE_TAP_PAID).index - 1)
        allowed_update.add(update.component(LIFE_TAP_PAID).index - 1)
    require(changed_existing(before[BASE], base) == allowed_base,
            "Unexpected existing base-object change")
    require(changed_existing(before[UPDATE], update) == allowed_update,
            "Unexpected existing Update6-object change")
    require(changed_existing(before[ORB], orb) == puncture["orb"],
            "Unexpected existing orb-object change")
    result = {BASE: base.to_bytes(), UPDATE: update.to_bytes(), ORB: orb.to_bytes()}
    issues = {}
    def reader(ref):
        return result.get(PREFIX + "assets/" + entity_check.entity_rel(ref))
    for key, data in result.items():
        require(EntityFile(data).to_bytes() == data, f"Output does not round-trip: {key}")
        problems = entity_check.check(data, original[key], read=reader)
        issues[key] = [str(i) for i in problems]
        require(not problems, f"Entity validation failed: {issues[key]}")
    report = {
        "normal_claw_finisher": {"damage_increase_percent": 25,
                                 "level_1_base_damage": 30, "blood": 5, "stagger": 10},
        "normal_claw_chain": {"hits": 5, "level_1_base_damage": 54, "blood": 13, "stagger": 18},
        "onslaught_arming_window_seconds": ONSLAUGHT_WINDOW_SECONDS,
        "mass_punishment_cruel_damage_excluded": True,
        "mass_punishment_vanilla_shortcut_unchanged": True,
        "cruel_strike_standalone_bonus_unchanged": True,
        "boiling_blood_paid_life_tap_added": boiling,
        "blood_reserve_unchanged_from_0411": False,
        "blood_reserve_native_graph_restored": True,
        "blood_reserve_capacity_percent": list(resources.RESERVE_BONUS),
        "blood_reserve_generation_percent": list(resources.RESERVE_BONUS),
        "blood_reserve_fractional_carry": "integer_hundredths_discarded_at_cap_or_reset",
        "blood_reserve_full_normal_form_trait_reset": False,
        "blood_reserve_life_tap_timer_preserved": True,
        "blood_reserve_readiness_request": "superseded_by_capacity_and_generation",
        "boiling_blood_regeneration_refresh": "implemented_replenish_on_expiry_untested",
        "boiling_blood_refresh_retry_limit_seconds": 1,
        "boiling_blood_any_regeneration_reader": "native_Character_Common_state",
        "boiling_blood_any_regeneration_bleed": "unfinished_direct_hit_exclusions_not_verified",
        "boiling_blood_requested_bleed_percent": 20,
        "boiling_blood_requested_bleed_seconds": 5,
        "puncture_kill_blood": list(resources.KILL_BLOOD),
        "puncture_integer_gain_selector": True,
        "puncture_native_event_routing": True,
        "puncture_repair_live_playtest": False,
        "life_tap_power_continuity": "native_interrupt_predicate_repair_needs_live_retest",
        "life_tap_native_activation_reference_missing": False,
        "life_tap_other_abilities_continuity": "not_changed_or_verified_by_this_repair",
        "puncture_bleed_requirement": False,
        "puncture_death_explosions_disabled": True,
        "puncture_stock_death_fx": False,
        "puncture_generic_ignite_override_detached": True,
        "seductive_provocation_unchanged": True,
        "changed_existing_objects": {
            BASE: sorted(allowed_base), UPDATE: sorted(allowed_update),
            ORB: sorted(puncture["orb"]),
        },
        "entity_check": issues,
        "live_playtest": False,
    }
    return result, report


def read_source(source: Path):
    require(sha(source.read_bytes()) == SOURCE_SHA256, "Expected the revised 0.4.11 source ZIP")
    with zipfile.ZipFile(source) as z:
        entries = z.infolist()
        require(len({i.filename for i in entries}) == len(entries), "Duplicate ZIP members")
        with tempfile.TemporaryDirectory(prefix="carmilla-source-") as tmp:
            safe_extract(z, Path(tmp))
        return entries, {i.filename: z.read(i) for i in entries}


def revise(source: Path, output: Path, *, boiling: bool = True):
    require(not output.exists(), f"Refusing to overwrite {output}")
    checks_path = output.with_suffix(".checks.json")
    require(not checks_path.exists(), f"Refusing to overwrite {checks_path}")
    entries, original = read_source(source)
    updated = dict(original)
    assets, validation = patch_entities(original, boiling=boiling)
    updated.update(assets)
    banks = [n for n in original if "/Text/Hero_Carmilla_Common~GAM.xls.LocalText.gen.Lang" in n]
    require(len(banks) == 13, "Expected 13 language banks")
    texts = {
        18: "• Maximum #BLOOD@ and #BLOOD@ generation increased by &+{0}%~",
        20: "• Sacrificing Health for #{0}@ second(s) grants #REGENERATION@ &+{1}~"
            "\n• Replenishes when it expires while still sacrificing Health",
        28: "• Each kill grants Carmilla &{0}~ #BLOOD@",
        40: "After #SPECIAL@, the next #DASH@ within "
            f"{ONSLAUGHT_WINDOW_SECONDS:g} seconds makes {{0}} rush forward, "
            "dealing &{1}%~ of #SPECIAL@'s base bite damage.",
    }
    if boiling:
        texts[20] = (
            "• Sacrificing Health for #{0}@ second(s) or using #Life Tap@ grants "
            "#REGENERATION@ &+{1}~\n• Replenishes when it expires while still sacrificing Health"
        )
    for n in banks:
        tf = parse_text_bytes(original[n], Path(n))
        require(write_text_file(tf) == original[n], "Text input does not round-trip")
        old = list(tf.entries)
        for i, text in texts.items():
            tf.entries[i] = text
        updated[n] = write_text_file(tf)
        after = parse_text_bytes(updated[n], Path(n))
        require({i for i, (a, b) in enumerate(zip(old, after.entries, strict=True)) if a != b}
                == set(texts), "Unexpected text edits")
    mk = PREFIX + "manifest.toml"
    manifest = original[mk].decode()
    require(tomllib.loads(manifest)["mod"]["version"] == "0.4.11", "Unexpected manifest version")
    updated[mk] = manifest.replace('version           = "0.4.11"',
                                   f'version           = "{VERSION}"', 1).encode()
    require(tomllib.loads(updated[mk].decode())["mod"]["version"] == VERSION,
            "Manifest version did not update")
    notes_key = PREFIX + "PATCH-NOTES.md"
    notes = (f"# Carmilla Rework {VERSION}\n\n" + changes_from_base_game(boiling=boiling)
             + "\n## Implementation status · 30 November 2026\n\n"
             "The author tested the previous 0.4.12 build: Puncture granted no BLOOD "
             "at any rarity, and Life Tap still interrupted POWER. Other changes were "
             "reported to look good, without a separate per-case test log. "
             "This repair changes Puncture to native integer BLOOD values and "
             "one-frame event routing; it needs another in-game test. "
             "Life Tap now has a POWER interruption guard patterned after Kintaro: "
             "a Life Tap TRAIT press alone cannot cancel the POWER loop, while other "
             "action inputs retain their existing interruption rules. The parallel "
             "payment route, native cost, eligibility and cooldown are preserved. "
             "This is an untested repair, not a confirmed fix. Other abilities were "
             "not changed by this POWER-specific repair. "
             "Cruel Strike and Mass Punishment use their vanilla card wording. "
             "The Mass Punishment damage exception remains implemented. "
             "Blood Reserve now preserves native capacity and increases both maximum "
             "BLOOD and generation by 20/30/40/50%. Fractional gains carry forward "
             "until the meter fills, BLOOD is consumed entirely, or the talent changes "
             "ownership. The TRAIT-reset design and BR-READY-01 are superseded. "
             "Blood Reserve and the Puncture repair still need live testing.\n\n"
             "Boiling Blood replenishes expired regeneration during continued "
             "qualifying health consumption, using the native all-source status "
             "state and a one-second retry lock. The default build also enables its "
             "paid-Life-Tap trigger. These changes need live testing. The requested "
             "20% direct-hit BLEED during ANY active REGENERATION remains UNFINISHED: "
             "the generic native on-hit stat does not establish the required "
             "self/status/prop exclusions. No partial BLEED coverage is advertised. "
             "See BOILING_BLOOD_HANDOFF.md and NATIVE_HOOK_EVIDENCE.md in the source.\n\n"
             "Normal claw finisher only: the first four hits remain 6 damage / 2 BLOOD / "
             "2 stagger each. Full chain: 54 damage / 13 BLOOD / 18 stagger. "
             "Damage figures are level-1 baselines before bonuses or target mitigation. "
             "Blood Lash, Mass Punishment and Heartbreak retain their own base values.\n")
    updated[notes_key] = notes.encode()
    vk = PREFIX + "validation.json"
    inherited = json.loads(original[vk])
    inherited.update(validation)
    inherited.update({
        "version": VERSION, "revision": "2026-11-30-native-power-regen-hooks",
        "source_zip_sha256": SOURCE_SHA256, "revision_live_playtest": False,
        "changed_tooltip_entries": sorted(texts), "restored_language_banks": len(banks),
    })
    updated[vk] = (json.dumps(inherited, indent=2) + "\n").encode()
    allowed = {BASE, ORB, mk, notes_key, vk, *banks}
    if boiling:
        allowed.add(UPDATE)
    changed = {n for n in original if original[n] != updated[n]}
    require(changed == allowed, "Archive diff escaped selected release scope")
    with tempfile.TemporaryDirectory(prefix="carmilla-candidate-") as tmp:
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
        with output.open("xb") as f:
            f.write(candidate.read_bytes())
    report = {
        "version": VERSION, "sourceSha256": SOURCE_SHA256,
        "zipSha256": sha(output.read_bytes()),
        "lint": {"errors": errors, "warnings": warnings},
        "changedMembers": sorted(changed),
        "unchangedMembers": sorted(set(original) - changed), "checks": inherited,
    }
    with checks_path.open("x") as f:
        f.write(json.dumps(report, indent=2) + "\n")
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--boiling", action="store_true", default=True,
                    help="Include the paid-Life-Tap trigger (now enabled by default)")
    args = ap.parse_args()
    print(json.dumps(revise(args.source, args.output, boiling=args.boiling), indent=2))


if __name__ == "__main__":
    main()
