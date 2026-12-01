# BB-REGEN-01 partly implemented; BB-HIT-02 unfinished

Latest author decision: refresh REGENERATION; while **ANY active REGENERATION**
is present and Boiling Blood is owned, direct ability hits apply **20% total
hit damage as BLEED over 5 seconds**. Self-damage, status ticks and props must
not trigger it.

The supplied Ravenswatch-mb folder resolves the native regeneration-status
reader. The new 0.4.12 native-hooks candidate implements **replenishment on
expiry during continued qualifying health sacrifice**, with a one-second retry
lock. It preserves native ownership, initial one-second sacrifice requirement,
rarity-scaled grant and FX. Paid Life Tap now triggers native Boiling regeneration
by default. These changes are **implemented, not game-tested**.

**The 20% BLEED secondary effect is NOT implemented.** Its tooltip does not
advertise it. The native generic BLEED-on-hit stat has the correct hit-damage
and five-second shape, but required self/status/prop exclusions are unverified.
Do not silently enable it or call the full request complete. The corpus also
lacks some Carmilla spawned-hit entities needed for a per-ability fallback.

See [native evidence and exact remaining task](NATIVE_HOOK_EVIDENCE.md).

Live checks: continuous health sacrifice across regen expiry; no per-frame
stacking; stop/restart sacrifice; existing item/teammate regen; paid/refused
Life Tap; talent loss, death, revive and co-op. Distinguish replenishment after
expiry from extending an active regeneration effect.
