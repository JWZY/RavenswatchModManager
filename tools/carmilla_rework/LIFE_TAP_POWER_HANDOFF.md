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
