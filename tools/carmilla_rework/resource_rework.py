"""0.4.12 resource talents, authored as native entity data (no runtime script)."""

from __future__ import annotations

import struct

from rsmm.engine import entity_graph as G
from rsmm.engine import entity_parts as P
from rsmm.engine.entity_graph_edit import EntityFile
from rsmm.engine.talent_writer import TalentWriter, link_to

from .revise_0411 import field, require

SEED = "carmilla-rework-0.4.12-resources"
PUNCTURE = "Skill Dash Blood"
PUNCTURE_AMOUNT = "Puncture Blood Per Kill"
PUNCTURE_LISTENER = "Puncture Kill Listener"
PUNCTURE_EVENT = "Event Puncture Kill Blood"
RESERVE = "Blood Reserve Trait Refresh"
RESERVE_CD = "State Blood Reserve Refresh Cooldown"
RESERVE_TIMER = "Blood Reserve Refresh Cooldown Timer"
RESERVE_AMOUNT = "Blood Reserve Refresh Cooldown Duration"
RESERVE_TEST = "Blood Reserve Full Normal Form Tester"
RESERVE_SENDER = "Blood Reserve Clear Trait Cooldown"
RARITIES = ("Common", "Rare", "Epic", "Legendary")
KILL_BLOOD = (7, 10, 13, 16)
RESET_SECONDS = (20, 17, 14, 11)


class PackageWriter(TalentWriter):
    """Resolve labels from the pinned entity, without an installed game corpus."""

    def link(self, name: str, cls: str, group: str = "") -> P.Link:
        path = f"{group}\\{name}" if group else name
        return P.Link(self.guid(name), f"[{self.ef._label(cls)}] {self.ef._scope()}\\{path}")


def read_num(source: P.Link, key: int, fallback: P.Num) -> P.Num:
    return P.Num(fallback.type, fallback.value, fallback.unit, source=source, key=key)


def replace_body(e: EntityFile, name: str, body: bytes) -> None:
    c = e.component(name)
    head = len(e.objects[c.index - 1]) - len(c.body)
    e.objects[c.index - 1][head:] = body


def prepend_value(e: EntityFile, w: TalentWriter, name: str,
                  condition: P.Link, value: P.Link) -> None:
    """A first branch keyed to the native one-frame gain event."""
    c = e.component(name)
    f = field(e, name, "entries")
    body = bytearray(c.body)
    count = struct.unpack_from("<I", body, f.offset)[0]
    entry = w._entry(read_num(condition, 0x0FD2832A, P.Num(P.BOOL, b"\0")),
                     read_num(value, 0x0FD2C965, P.Num.int(0)))
    body[f.offset + 4:f.offset + 4] = entry
    struct.pack_into("<I", body, f.offset, count + 1)
    replace_body(e, name, body)


def card_number(e: EntityFile, desc: str, source: str) -> None:
    e.set_ref(desc, "obj_4[0]", source)
    c = e.component(desc)
    slot = field(e, desc, "obj_4")
    # The native slot ends in its display option then END. Both seconds and
    # flat BLOOD use plain display (0), not the old percent/damage formats.
    body = bytearray(c.body)
    require(body[slot.offset + slot.size - 4:slot.offset + slot.size] == P._E,
            "Unexpected card slot terminator")
    struct.pack_into("<I", body, slot.offset + slot.size - 8, 0)
    replace_body(e, desc, body)


def disable_explosions(e: EntityFile) -> set[int]:
    """Cut each marker at its damage-debuff condition; retain BLEED itself."""
    changed = set()
    for c in list(e.graph().components):
        if c.cls != "oCDtEntityCpntDamageSettings":
            continue
        f = field(e, c.name, "bytes_36")
        count = struct.unpack_from("<I", c.body, f.offset)[0]
        ids = struct.unpack_from(f"<{count}I", c.body, f.offset + 4)
        for i, oid in enumerate(ids):
            sub = G.Component(oid + 1, e._class(oid), "", "", b"", None,
                              body=bytes(e.objects[oid]), classes=[x.name for x in e.cf.classes])
            if not any(t.kind == "ref" and t.text.endswith("\\Puncture Death Explosion Marker")
                       for t in G.tokens(sub)):
                continue
            changed.add(e.switch_off_subobject(c.name, "bytes_36", i))
    return changed


def patch_puncture(base: EntityFile, orb: EntityFile) -> dict[str, set[int]]:
    disabled_base = disable_explosions(base)
    disabled_orb = disable_explosions(orb)
    require(len(disabled_base) == 4 and len(disabled_orb) == 2,
            "Expected six Puncture death-explosion marker applications")
    # Remove the old talent's override of generic Ignite explosion damage.
    # Its unused local component stays to preserve object identities; the
    # inherited game component now supplies unrelated Ignite explosions again.
    require(base.component("Ignite Explosion Damage").override is not None,
            "Expected the old Puncture explosion override")
    base.set_override("Ignite Explosion Damage", bytes(16), "")
    w = PackageWriter(base, SEED, PUNCTURE)
    # BLOOD reads the integer output (0x0FD2C965). TalentWriter.rarity writes
    # FLOAT selectors (mode 0): using one here left every tier at zero in game.
    # Clone Carmilla's native integer rarity selector, including mode 1 and
    # its tier accessors, then change only the four integer amounts.
    native = "Skill Dash Blood Value Selector"
    require(all("int " in row.text for row in field(base, native, "entries").items),
            "Expected a native integer BLOOD selector")
    base.clone([native], rename={native: PUNCTURE_AMOUNT}, seed=SEED + ":kill-blood-int")
    for i, value in enumerate(reversed(KILL_BLOOD)):
        base.set_value(PUNCTURE_AMOUNT, f"entries[{i}][1]", value)
    amount = link_to(base, PUNCTURE_AMOUNT)
    # Match native attack/Life Tap routing: the one-frame event itself is the
    # source flag. No separate persistent flag or same-activation clear race.
    gain = w.state(PUNCTURE_EVENT, activates=[link_to(base, "Event Blood Gain")], mode=0)
    # Self-dispatcher only. No world/nearby-death listener and no BLEED filter.
    w._add("oCEntityCpntNamedEventListenerSettings", PUNCTURE_LISTENER, {
        "event": "ENEMY_KILLED", "on_event": gain, "while_state?": P.Link(),
        "flag_190": 0, "mode_191": 0}, flags=0x1, mode=0)
    base.add_ref(PUNCTURE, "while_active", PUNCTURE_LISTENER)
    prepend_value(base, w, "Blood Gain Selector", gain, amount)
    card_number(base, "Skill String Desc Dash Blood", PUNCTURE_AMOUNT)
    changed = disabled_base | {base.component(n).index - 1 for n in (
        PUNCTURE, "Blood Gain Selector", "Skill String Desc Dash Blood", "Ignite Explosion Damage")}
    return {"base": changed, "orb": disabled_orb}


def state_test(w: TalentWriter, source: P.Link, active: bool) -> int:
    return w.sub("oCEntityCpntSimpleBoolTestSettings", P.num_bytes(
        read_num(source, 0x0FD2832A if active else 0x0FD2833C, P.Num(P.BOOL, b"\0")), w.ci)
        + struct.pack("<I", 0))


def patch_reserve(base: EntityFile, update: EntityFile) -> set[int]:
    # In this release Life Tap uses a separate timer, not a slot cooldown.
    # CLEAR_TRAIT_CD cannot clear that timer. Assert the contract rather than
    # silently assuming that two controllers sharing TRAIT are interchangeable.
    require(field(update, "Trait Life Tap Controller", "value_4").text == "f32 0"
            and field(update, "Trait Life Tap Controller", "value_11").text == "bool False",
            "Life Tap must retain its separate cooldown timer")
    require(field(update, "Skill Trait Life Tap Cooldown", "value").text == "f32 10",
            "Unexpected Life Tap timer duration")
    w = PackageWriter(base, SEED, "Skill Passive Blood Reserve")
    w.rarity(RESERVE_AMOUNT, link_to(base, "Skill Controller Passive Blood Reserve"),
             dict(zip(RARITIES, RESET_SECONDS, strict=True)))
    cd = w.link(RESERVE_CD, "oCEntityCpntStateSettings", w.group)
    timer = w.timer(RESERVE_TIMER, RESET_SECONDS[0], cd)
    base.set_ref(RESERVE_TIMER, "duration", RESERVE_AMOUNT)
    me = w.sub("oCSelfEntityCollectorSettings", P.num_bytes(P.Num(P.BOOL, b"\1"), w.ci))
    sender = w._add("oCEntityCpntNamedEventSenderSettings", RESERVE_SENDER, {
        "event": "CLEAR_TRAIT_CD", "broadcast": 0,
        "targets": w.ids("oCEntityCollectorSelectorSettings", [me]),
        "flag_1c0": 0, "flag_1c1": 0, "flag_120": 1,
        "payload": P.Num(P.BOOL, b"\1"), "flag_1c2": 1}, flags=0x10001, mode=0)
    w.state(RESERVE_CD, activates=[timer, sender], flags=0x1, mode=2)
    # max <= current: native comparison 5, also used by the empty-BLOOD test.
    full = w.sub("oCEntityCpntIntTestSettings", P.num_bytes(read_num(
        link_to(base, "Blood Max Operation Value"), 0x0FD2C965, P.Num.int(100)), w.ci)
        + P.num_bytes(read_num(link_to(base, "Blood Current Store"), 0x0FD2C965,
                              P.Num.int(0)), w.ci) + struct.pack("<I", 5))
    # UNFINISHED BR-READY-01 (author requested 2026-11-30): add a grounded native
    # transformation-cooldown predicate HERE, before cd starts either the timer
    # or reset sender. The current three tests still allow a wasted ready-TRAIT
    # proc. No verified getter/condition is available in this partial corpus.
    # Do not substitute R.ability.ready(), an input lock, or a guessed timer.
    # See TRAIT_READINESS_HANDOFF.md for required evidence and acceptance cases.
    tests = [full, state_test(w, link_to(base, "State Trait Ability Active"), False),
             state_test(w, cd, False)]
    tester = w._add("oCEntityCpntTesterSettings", RESERVE_TEST, {
        "on_true": cd, "ref_2": P.Link(), "on_false": P.Link(), "ref_4": P.Link(),
        "test": w.obj("oCCombinerCpntTestSettings", b"\0\1"
                      + struct.pack(f"<I{len(tests)}I", len(tests), *tests)),
        "ref_6": P.Link(), "ref_7": P.Link()}, flags=0x1, mode=0)
    w.state("Event Blood Reserve Refresh Cleanup", deactivates=[cd, timer], mode=0)
    w.state(RESERVE, while_active=[tester], flags=0x1, mode=2)
    base.add_ref(RESERVE, "on_exit?", "Event Blood Reserve Refresh Cleanup")
    # The old owned state drives native capacity math. Replace ownership, leaving
    # its off branch to supply zero capacity bonus without changing shared math.
    base.set_ref("Skill Controller Passive Blood Reserve", "ref_3", RESERVE)
    base.set_ref("Skill Controller Passive Blood Reserve", "value_12", RESERVE_AMOUNT)
    base.set_ref("Skill Controller Passive Blood Reserve", "value_13", RESERVE_TIMER)
    card_number(base, "Skill String Desc Passive Blood Reserve", RESERVE_AMOUNT)
    return {base.component(n).index - 1 for n in (
        "Skill Controller Passive Blood Reserve", "Skill String Desc Passive Blood Reserve")}
