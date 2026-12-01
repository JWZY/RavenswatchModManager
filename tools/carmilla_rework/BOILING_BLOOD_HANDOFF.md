# Boiling Blood — regeneration refresh only

Current scope, 1 December 2026: replenishment after expiry during continued
qualifying health sacrifice. **Life Tap must not trigger Boiling Blood.** The
20% BLEED secondary effect is deferred and is not outstanding release work.
This supersedes the prior paid-Life-Tap hook and BLEED implementation request.

The 0.4.12 regeneration-only candidate preserves native ownership, initial
one-second sacrifice requirement, rarity-scaled regeneration and FX. The shared
native status state prevents granting over existing regeneration; a one-second
retry lock bounds attempts. This is replenishment after expiry, not continuous
extension of an active buff. **Implemented, not game-tested.**

The builder no longer contains the paid-Life-Tap hook or its optional flag.
Both Life Tap payment events and the Update6 entity match the pinned source.
The card describes only health sacrifice and regeneration replenishment.
No generic BLEED-on-hit stat is added.

Live checks: continued sacrifice through expiry; stop/restart; overlapping
regeneration; no new regeneration from Life Tap alone; talent loss/death/revive
and co-op. Life Tap’s separate POWER interruption repair remains in place and
still needs a live retest.

[Native evidence](NATIVE_HOOK_EVIDENCE.md) retains the earlier BLEED investigation
as deferred research only. Do not resume or enable it without a new request.
