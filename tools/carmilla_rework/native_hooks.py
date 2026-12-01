"""Native-data repairs grounded in the supplied Ravenswatch-mb corpus.

No executable addresses or game writes. See NATIVE_HOOK_EVIDENCE.md for the
source hashes, native reference patterns and remaining BLEED limitation.
"""

import struct

from rsmm.engine import entity_parts as P
from rsmm.engine.talent_writer import link_to

from .resource_rework import PackageWriter, boolean, replace_body
from .revise_0411 import require

SEED = "carmilla-0412-native-hooks"
REGEN = P.Link(bytes.fromhex("045e73fa58ca0f4cb59c2cdb9485f4ea"),
               "[State] Character_Common\\Buff Regeneration\\State Has Regeneration Modifier")
BOILING_TEST = "Skill Passive Life Use Regen Proc Tester"
BOILING_PROC = "Event Skill Passive Life Use Regen Proc"
REFRESH_LOCK = "Boiling Blood Refresh Lock"
REFRESH_TIMER = "Boiling Blood Refresh Lock Timer"
POWER_INTERRUPT = "Primary Abillity Is Interruptible Condition"
OTHER_INPUT = "Life Tap Power Other Action Input"
ALLOW_INTERRUPT = "Life Tap Power Allows Interruption"


def bool_test(w, value):
    return w.sub("oCEntityCpntSimpleBoolTestSettings",
                 P.num_bytes(value, w.ci) + struct.pack("<I", 0))


def combiner(w, ids, *, all_of=True):
    return w.obj("oCCombinerCpntTestSettings", bytes((0, int(all_of)))
                 + struct.pack(f"<I{len(ids)}I", len(ids), *ids))


def predicate(w, name, tests, *, all_of=True):
    return w._add("oCEntityCpntTesterSettings", name, {
        "on_true": P.Link(), "ref_2": P.Link(), "on_false": P.Link(),
        "ref_4": P.Link(), "test": combiner(w, tests, all_of=all_of),
        "ref_6": P.Link(), "ref_7": P.Link()}, flags=0x101, mode=0)


def append_tests(e, w, name, extra):
    original = P.decode(e.component(name))["test"]
    require(original[8:10] == b"\0\1", f"Expected native AND: {name}")
    count = struct.unpack_from("<I", original, 10)[0]
    ids = list(struct.unpack_from(f"<{count}I", original, 14))
    values = P.decode(e.component(name))
    values["test"] = combiner(w, [*ids, *extra])
    replace_body(e, name, P.encode(e.component(name).cls, values, w.ci))


def patch_power_life_tap(base):
    """Keep the native loop interruptible by other buttons, not by Life Tap.

    Kintaro's native interrupt predicates enumerate other ability inputs and
    omit TRAIT, while a separate tester handles TRAIT alongside the action.
    The previous candidate added only the parallel input tester. POWER could
    still be cancelled by the ordinary action-selection path before it ran.

    Do not gate on health/cooldown here: an unavailable Life Tap press must not
    cancel POWER either. Payment still uses the existing stricter eligibility.
    Exclude POWER from other inputs because it is already being HELD.
    """
    w = PackageWriter(base, SEED, "Skill Trait Life Tap")
    native = P.decode(base.component(POWER_INTERRUPT))["test"]
    require(struct.unpack_from("<I", native, 10)[0] == 1,
            "Expected Carmilla's native POWER-loop interruption predicate")
    # Same mapped inputs used by Kintaro's interrupt predicates. ATTACK is
    # confirmed in Dismounted Ability Defensive Interruptible Condition.
    hero = P.Link()
    for i in base.subtree({base.component("Primary Ability Has Been Released Tester").index - 1}):
        if base._class(i) == "oCEntityCpntSimpleBoolTestSettings":
            hero = P._num(bytes(base.objects[i]), 4).source
    require(hero and not hero.empty, "Missing native mapped-input owner")
    inputs = (0x15E13A3B, 0x15E13A3F, 0x15E13A41, 0x15E13A45, 0x183A61A8)
    other = predicate(w, OTHER_INPUT, [bool_test(w, boolean(hero, k)) for k in inputs],
                      all_of=False)
    # OR: ordinary TRAIT mode, TRAIT released, or another requested action.
    # Negate the native boolean using SimpleBoolTest mode 1.
    def negative(value):
        return w.sub("oCEntityCpntSimpleBoolTestSettings",
                     P.num_bytes(value, w.ci) + struct.pack("<I", 1))
    allow = predicate(w, ALLOW_INTERRUPT, [
        negative(boolean(link_to(base, "Trait Abillity Is Life Tap Condition"), 0x103B05AF)),
        negative(boolean(hero, 0x15E13A43)),
        bool_test(w, boolean(other, 0x103B05AF)),
    ], all_of=False)
    append_tests(base, w, POWER_INTERRUPT, [bool_test(w, boolean(allow, 0x103B05AF))])
    return {base.component(POWER_INTERRUPT).index - 1}


def patch_boiling_refresh(base):
    """Replenish expired regen during continued qualifying health consumption.

    Preserve native ownership, one-second consumption threshold, grant and FX.
    A real shared status predicate avoids stacking over existing regeneration.
    A one-second lock bounds retries if a grant is rejected or state updates
    arrive later. No timer is used as a substitute for regeneration presence.
    """
    w = PackageWriter(base, SEED, "Skill Passive Life Use Regen")
    timer = w.link(REFRESH_TIMER, "oCEntityCpntTimerSettings", w.group)
    lock = w.state(REFRESH_LOCK, while_active=[timer], flags=0x1, mode=1)
    w.timer(REFRESH_TIMER, 1.0, lock)
    append_tests(base, w, BOILING_TEST, [
        bool_test(w, boolean(REGEN, 0x0FD2833C)),
        bool_test(w, boolean(lock, 0x0FD2833C)),
    ])
    native = P.decode(base.component(BOILING_PROC))
    require(native["deactivates?"] == [link_to(base, BOILING_TEST)],
            "Unexpected native regeneration tester shutdown")
    base.remove_ref(BOILING_PROC, "deactivates?", 0)
    base.add_ref(BOILING_PROC, "activates", REFRESH_LOCK)
    return {base.component(n).index - 1 for n in (BOILING_TEST, BOILING_PROC)}
