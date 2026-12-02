# LT-POWER-01 — repair implemented, live retest required

The author confirmed that the earlier 0.4.12 finisher build still interrupted
POWER. That failed build remains the public prerelease. The new local
native-hooks candidate adds the missing voluntary-interruption guard patterned
after Kintaro's native parallel TRAIT handling. **Do not mark it confirmed fixed
until tested in game.**

A Life Tap TRAIT press alone no longer satisfies the POWER-loop interruption
predicate. ATTACK, SPECIAL, DEFENSE, DASH and ULTIMATE retain their existing
ability to interrupt. Held POWER itself does not bypass the guard. Normal
TRAIT mode retains the original condition. Even a refused Life Tap press is
protected; payment still separately requires ownership, Winged Form, sufficient
health, cooldown availability, unlocked inputs and a fresh press.

The existing mapped-input listener/payment route and native ordinary TRAIT
controller/selector/UI remain intact. The same POWER orb/channel/charge is
retained in data; no restart or respawn workaround is introduced. This pass
changes POWER only: other-action continuity remains unimplemented/unverified.

See [native pattern and evidence](NATIVE_HOOK_EVIDENCE.md).

## Acceptance

1. Hold POWER in Winged Form with Life Tap; tap TRAIT. One health payment,
   one BLOOD gain, same orb/charge/channel.
2. Hold TRAIT past ten seconds: no repeated purchase until release/new press.
3. On cooldown, below health cost, unowned, normal form, locked, dead: retain
   normal input restrictions; refused Life Tap alone must not cancel POWER.
4. With TRAIT held, DASH or another ability should still interrupt normally.
5. Release POWER naturally; normal TRAIT transformation still animates. Check
   keyboard/controller, Gust/Angel and Demon effects and UI cooldown feedback.
6. Check other actions separately; this repair does not assert they are fixed.

Original report, preserved:
> puncture gets 0 blood at all levels, and also the life tap thing you hooked up still interrupts POWER. can you make life tap work like either kintaro's trait or mad hat?

## Beowulf Cyclone reference — supplied 1 December 2026

The author supplied another modder's report and a screenshot of their manifest
changes. Reported pattern: `State Basic Spin.while_active` runs a repeating
4-second `Cyclone Power Timer`, which invokes a talent tester, then
`Event Cyclone Power Active`, then a cloned shockwave spawner. This triggers an
effect without selecting a new ability action. The author says it apparently
worked; the pasted earlier inspection explicitly did not perform an in-game
aiming check. Treat this as reported evidence, not an independently reproduced
Carmilla result. The actual Spin2WinBeo manifest was not supplied locally.

Checked against the 0.4.12 regeneration-only source ZIP, SHA-256
`a542c2f6f06f6425f7ceaaf7a5e3c10ba381f91dd32f279e9b87296addb5253a`:

- Carmilla already has the equivalent direct-event route: fresh mapped TRAIT
  press → `Life Tap Channel Press Eligible` → `Event Life Tap Instant Activation`
  → existing paid event (health cost, BLOOD, FX and cooldown).
- Update6's `Life Tap Normal Action Available` excludes the active POWER state
  from ordinary Life Tap controller eligibility. The newer base POWER guard
  additionally prevents a Life Tap press alone from allowing interruption.
- The paid event has no explicit POWER shutdown or animation state reference.
  This does not prove that its health-damage payload has no engine side effects.
- Beowulf's timer introduces no second ability-button request. Carmilla's manual
  TRAIT input still requires that arbitration check; timer success alone cannot
  establish that the input path is fixed.

Keep Life Tap manual, once per fresh press, with native eligibility/payment and
cooldown. Do not port the repeating timer into normal gameplay. No new gameplay
change follows from this reference alone; the current guard still needs a live
retest. If it fails, a separate diagnostic can fire the SAME payment event from
an in-channel timer, with no TRAIT press: continuity then would isolate the
remaining problem to input/action selection; interruption would implicate the
payload or channel-state rules. That diagnostic is a proposed investigation,
not implemented or included in the package. Normal TRAIT animation stays intact;
Boiling remains regeneration-only and has no Life Tap trigger.
