# LT-POWER-01 — Life Tap still interrupts POWER

**Author-confirmed failure; UNFIXED.** Reported 30 November 2026 after testing
the 0.4.12 finisher release, ZIP SHA-256
`1e46e20c5cf97c22b053b8db5255d6924122bc0cba1a830bf9ede315e62af499`.

> puncture gets 0 blood at all levels, and also the life tap thing you hooked up still interrupts POWER. can you make life tap work like either kintaro's trait or mad hat?

> everythig else looks good

The Puncture repair does not change Life Tap. Do not report POWER continuity as
fixed, untested-only, or confirmed because the input graph passes a data check.
Mad Hat is the magical item, not a hero named Mad Hatter.

## Intended result

Life Tap is an instant health payment / BLOOD refill alongside the current
action. POWER must keep the same orb, channel timer and accumulated charge.
Normal TRAIT transformation retains its existing animation and channel.
Keep talent ownership, Winged Form, minimum health and ten-second cooldown
checks. A held TRAIT button must not repeat purchases when the timer expires.

## What was inspected locally

The hash-pinned 0.4.11 source and tested 0.4.12 release contain Carmilla base,
Update6, orb and a partial life bar. They do not contain native Kintaro, the
Mad Hat item, Hero_Common or the executable. The repository records component
layouts, but several ability-controller switches still have mechanical names.

- Base `Trait Ability Controller Selector` still selects `Trait Life Tap
  Controller` when `Trait Abillity Is Life Tap Condition` is true; otherwise it
  selects the ordinary transformation controller.
- Update6 `Trait Life Tap Controller.ref_2` invokes `Event Life Tap Instant
  Activation`, with no animation. Its `value_15` reads `Life Tap Normal Action
  Available`, intended to allow the ordinary action only outside POWER.
- `Life Tap Normal Action Available` ANDs native Life Tap eligibility with
  `State Primary Ability` inactive.
- `Life Tap Trait Input Listener` reads the mapped TRAIT button from the native
  hero controller (`hero_ability.RELEASE_INPUT['trait']`). It holds `Life Tap
  Trait Button Held`; a fresh hold enters `Life Tap Channel Press Eligible`.
- That gate requires Life Tap eligibility, `State Primary Ability` active and
  `Flag Disable All Abilities` inactive. It fires the same instant-payment event.
- `Event Skill Trait Life Tap Active` keeps native self-damage, BLOOD gain,
  feedback, heal-buff tester and Update6's separate cooldown timer.

The retained ability controller is a cancellation suspect, not a proven root
cause. The raw-input path's ordering and eligibility also need checking.
Do not guess `value_9`, `value_10` or other unnamed switches. Do not delete the
controller/selector branch merely to bypass cancellation: it may also own the
TRAIT icon, feedback or input routing. No such speculative patch is shipped.

## Evidence needed

Read matching pristine native entities (plus inheritance/update layers):

- `EntitySettings/Heroes/Hero_Kintaro/` — on-foot bear-command and mounted
  TRAIT handling; distinguish them from the mount/dismount animation.
- Mad Hat's actual item activation/health-cost graph under
  `EntitySettings/Objects/Magical_Objects/`, plus its referenced hero/common
  components. `Cursed/Mad_Hat_Countdown_Feedback.entity.ot` is an observed
  resource name, **not proof that it contains the activation controller**.
- `EntitySettings/Heroes/Hero_Common/` and `EntitySettings/Character_Common/`.
- Carmilla's current pristine base and Update6 entities.

If the data does not establish interrupt semantics, inspect the controller's
native implementation. Any new runtime capability belongs in the SDK with
normal validation; no raw addresses or memory access in the mod.

## Acceptance

1. Hold POWER; tap TRAIT in Winged Form with Life Tap. Health is paid once,
   BLOOD increases once, and the original orb/channel/charge continues.
2. Repeat during ATTACK, SPECIAL and DEFENSE; each existing action continues.
3. Repeat without the talent, in normal form, below health cost, on cooldown,
   during a hard input lock and while dead. No unauthorized payment/refill.
4. Hold TRAIT longer than its cooldown. One use until release and a new press.
5. Normal transformation still animates; Life Tap's icon/timer feedback remains.
6. Check keyboard and controller bindings, and multiplayer ownership separately.
