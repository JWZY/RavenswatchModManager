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
RESERVE = "Skill Passive Blood Reserve"
RESERVE_AMOUNT = "Skill Passive Blood Reserve Extra Multiplier Selector"
RESERVE_PERCENT = "Blood Reserve Generation Percent"
RESERVE_TOTAL = "Blood Reserve Gain Hundredths Store"
RESERVE_WHOLE = "Blood Reserve Whole Gain"
RESERVE_CARRY = "Blood Reserve Fraction Store"
RESERVE_RESET = "Event Blood Reserve Fraction Reset"
RARITIES = ("Common", "Rare", "Epic", "Legendary")
KILL_BLOOD = (7, 10, 13, 16)
RESERVE_BONUS = (20, 30, 40, 50)
ADD, SUBTRACT, MULTIPLY, DIVIDE = 0x17AF9527, 0x17AF9539, 0x17B29BE2, 0x17B29BEC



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


def integer_selector(w: TalentWriter, name: str,
                     entries: list[tuple[P.Num, P.Num]]) -> P.Link:
    """Use native selector mode 1 when consumers request integer output."""
    body = (struct.pack("<II", 1, len(entries))
            + b"".join(w._entry(c, v) for c, v in entries)
            + b"\0\0" + P.num_bytes(P.Num(P.BOOL, b"\0"), w.ci))
    return w.add("oCEntityCpntValueSelectorSettings", name, flags=0x101,
                 group=w.group, body=body)


def operation(w: TalentWriter, name: str, opcode: int, *values: P.Num) -> P.Link:
    node = w.obj("oCEntityCpntNodeSettings", struct.pack("<II", opcode, len(values))
                 + b"".join(struct.pack("<Ii", 0, -1) + P.num_bytes(v, w.ci)
                            for v in values))
    return w._add("oCEntityCpntValueOperationsSettings", name,
                  {"operations": node}, flags=0x101)


def integer(e: EntityFile, name: str) -> P.Num:
    c = e.component(name)
    return read_num(link_to(e, name), e.INT_ACCESSOR[c.cls], P.Num.int(0))


def boolean(source: P.Link, key: int = 0x0FD2832A) -> P.Num:
    return read_num(source, key, P.Num(P.BOOL, b"\0"))


def patch_reserve(base: EntityFile, update: EntityFile) -> set[int]:
    """Keep native capacity/ownership; scale the central gain, retaining fractions.

    BLOOD is stored as an integer. Use integer hundredths to avoid losing 0.4
    from each Common normal hit, and to avoid accumulating float roundoff.
    Snapshot the numerator before native gain/clamp/store, then save its
    remainder AFTER the clamp. No overflow credit survives a full meter.
    The normal healing path still reads the original, unscaled gain selector.
    """
    del update  # Update6 inherits this central path and the capacity state.
    for i, percent in enumerate(reversed(RESERVE_BONUS)):
        base.set_value(RESERVE_AMOUNT, f"entries[{i}][1]", percent / 100)
    w = PackageWriter(base, SEED, RESERVE)
    # Integer tier values: never read a float selector through an int accessor.
    donor = "Skill Dash Blood Value Selector"
    base.clone([donor], rename={donor: RESERVE_PERCENT}, seed=SEED + ":reserve-percent")
    for i, percent in enumerate(reversed(RESERVE_BONUS)):
        base.set_value(RESERVE_PERCENT, f"entries[{i}][1]", percent)
        if i < 3:
            base.set_ref(RESERVE_PERCENT, f"entries[{i}][0]",
                         "Skill Controller Passive Blood Reserve")
    owned = link_to(base, RESERVE)
    true = P.Num(P.BOOL, b"\1")
    integer_selector(w, "Blood Reserve Owned Generation Percent", [
        (boolean(owned), integer(base, RESERVE_PERCENT)), (true, P.Num.int(0))])
    operation(w, "Blood Reserve Generation Factor", ADD, P.Num.int(100),
              integer(base, "Blood Reserve Owned Generation Percent"))
    operation(w, "Blood Reserve Scaled Gain Hundredths", MULTIPLY,
              integer(base, "Blood Gain Selector"),
              integer(base, "Blood Reserve Generation Factor"))
    # Forward links are stable under the writer's deterministic GUID scheme.
    carry = w.link(RESERVE_CARRY, "oCEntityCpntValueSettings", w.group)
    reset = w.link(RESERVE_RESET, "oCEntityCpntStateSettings", w.group)
    integer_selector(w, "Blood Reserve Owned Fraction", [
        (boolean(owned), read_num(carry, 0x0FD2C965, P.Num.int(0))),
        (true, P.Num.int(0))])
    operation(w, "Blood Reserve Pending Hundredths", ADD,
              integer(base, "Blood Reserve Scaled Gain Hundredths"),
              integer(base, "Blood Reserve Owned Fraction"))
    w._add("oCEntityCpntValueSettings", RESERVE_TOTAL, {
        "value": integer(base, "Blood Reserve Pending Hundredths"), "flag": 0},
        flags=0x10001, mode=0)
    operation(w, RESERVE_WHOLE, DIVIDE, integer(base, RESERVE_TOTAL), P.Num.int(100))
    operation(w, "Blood Reserve Applied Hundredths", MULTIPLY,
              integer(base, RESERVE_WHOLE), P.Num.int(100))
    operation(w, "Blood Reserve Remaining Hundredths", SUBTRACT,
              integer(base, RESERVE_TOTAL), integer(base, "Blood Reserve Applied Hundredths"))
    full_test = w.sub("oCEntityCpntIntTestSettings",
        P.num_bytes(integer(base, "Blood Max Operation Value"), w.ci)
        + P.num_bytes(integer(base, "Blood Current Store"), w.ci) + struct.pack("<I", 5))
    full = w._add("oCEntityCpntTesterSettings", "Blood Reserve Full Meter", {
        "on_true": P.Link(), "ref_2": P.Link(), "on_false": P.Link(), "ref_4": P.Link(),
        "test": w.obj("oCCombinerCpntTestSettings", b"\0\1" + struct.pack("<II", 1, full_test)),
        "ref_6": P.Link(), "ref_7": P.Link()}, flags=0x101, mode=0)
    integer_selector(w, "Blood Reserve Fraction Selector", [
        (boolean(reset), P.Num.int(0)),
        (boolean(link_to(base, "Event Blood Consume All")), P.Num.int(0)),
        (boolean(owned, 0x0FD2833C), P.Num.int(0)),
        (boolean(full, 0x103B05AF), P.Num.int(0)),
        (true, integer(base, "Blood Reserve Remaining Hundredths"))])
    w._add("oCEntityCpntValueSettings", RESERVE_CARRY, {
        "value": integer(base, "Blood Reserve Fraction Selector"), "flag": 0},
        flags=0x10001, mode=0)
    w.state(RESERVE_RESET, activates=[carry], mode=0)
    base.add_ref(RESERVE, "activates", RESERVE_RESET)
    base.add_ref(RESERVE, "on_exit?", RESERVE_RESET)
    base.add_ref("Event Blood Consume All", "activates", RESERVE_CARRY)
    base.insert_ref("Event Blood Gain", "activates", 2, RESERVE_TOTAL)
    base.insert_ref("Event Blood Gain", "activates", 5, RESERVE_CARRY)
    # Change the input to the native multiply, leaving its multiplier, maximum
    # clamp, storage, UI, healing, loss and consumption paths in place.
    ids = base.subtree({base.component("Blood Gain Operation Store").index - 1})
    gain = base.component("Blood Gain Selector").guid
    multiplier = base.component("Blood Gain Multiplier Selector").guid
    targets = [i for i in ids if gain in base.objects[i] and multiplier in base.objects[i]]
    require(len(targets) == 1, "Expected one central native gain multiplication")
    oid = targets[0]
    old = bytes(base.objects[oid])
    old_picker = P.num_bytes(integer(base, "Blood Gain Selector"), w.ci)
    require(old.count(old_picker) == 1, "Expected one integer gain input")
    base.objects[oid][:] = old.replace(old_picker, P.num_bytes(integer(base, RESERVE_WHOLE), w.ci))
    return {oid, *(base.component(n).index - 1 for n in (
        RESERVE_AMOUNT, RESERVE, "Event Blood Gain", "Event Blood Consume All"))}
