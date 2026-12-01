# Current 0.4.12 native-hooks candidate

Updated 30 November 2026. **Local candidate, not uploaded as a release.** The
public prerelease remains the earlier finisher build. Version stays 0.4.12.

- **Life Tap / POWER:** Added a Kintaro-style interruption guard. A Life Tap
  press alone cannot cancel the POWER loop; other action inputs retain normal
  interruption. Costs, eligibility, fresh-press handling, cooldown, orb and
  charge are unchanged. **Implemented repair; live retest required.** Other
  active abilities were not changed by this POWER-specific repair.
- **Boiling Blood:** Replenishes REGENERATION after expiry while continuing
  qualifying health sacrifice. Native all-source status detection prevents
  stacking over an existing source; retries are limited to once per second.
  Paid Life Tap also triggers its native regeneration. **Implemented, untested.**
- **Boiling Blood 20% BLEED:** **UNFINISHED.** Actual-hit scaling exists in a
  generic native stat, but direct-hit/self/status/prop exclusions remain
  unverified. The card does not advertise this effect.
- **Blood Reserve:** +20/30/40/50% maximum BLOOD and generation, with fractional
  carry. The TRAIT-reset design and BR-READY-01 are superseded. Needs live tests.
- **Puncture:** 7/10/13/16 BLOOD per kill, with the integer/event-routing repair.
  The repair still needs a live retest, including simultaneous kills/co-op.
- **Cruel Strike / Mass Punishment:** Vanilla card descriptions; MP still
  excludes Cruel's damage bonus and retains the finisher shortcut.

**43 focused tests passed.** Package lint: 0 errors, 1 inherited material warning.
Tests cover serialized predicates, other-button interruption, native grants and
costs preserved, gain arithmetic, fractional carry, exact object/archive diffs,
all-language tooltips and reproducible ZIPs. They do not execute Ravenswatch.

File: `carmilla-rework-0.4.12-native-hooks.zip`
SHA-256: `093ef6a8d169853ae6447f05760a260c1a0050aabc99a382df7042e88eb5b389`

[Native evidence and remaining task](https://github.com/JWZY/RavenswatchModManager/blob/codex/carmilla-0.4.12/tools/carmilla_rework/NATIVE_HOOK_EVIDENCE.md) ·
[Builder](https://github.com/JWZY/RavenswatchModManager/blob/codex/carmilla-0.4.12/tools/carmilla_rework/revise_0412.py)

### Changes from base game

- **Tearing:** ATTACK finisher damage, BLOOD generation and stagger increased by **25%**, to **30 damage / 5 BLOOD / 10 stagger** from **24 / 4 / 8** (base values).
- **Impalement:** No longer consumes BLOOD in **Winged Form**.
- **Life Tap:** Activation animation removed.
- **Seductive Provocation:** Can now affect **bosses**.
- **Onslaught:** After SPECIAL, the next **DASH** within **6 seconds** triggers the rush, dealing **30/40/50/60%** of SPECIAL’s base bite damage and **15 stagger** at every rarity, without copying bite effects or applying the former hit-stun.
- **Blood Reserve:** Maximum BLOOD and BLOOD generation increased by **20/30/40/50%**.
- **(New Behavior) Blood Rage:** On quest completion, POWER’s orb hits and explosions apply **40/50/60/70%** of each hit’s damage as **BLEED over 5 seconds**.
- **(New Behavior) Puncture:** Each kill grants Carmilla **7/10/13/16 BLOOD**.
- **Mass Punishment:** No longer gains Cruel Strike’s damage bonus; the combo-finisher shortcut is retained.
- **Boiling Blood:** Replenishes expired REGENERATION while continuing to sacrifice Health for an ability.
- **Boiling Blood:** Paying health with Life Tap also triggers its existing regeneration.

## Next live checks

1. Hold POWER and tap Life Tap: same orb/charge/channel, one cost and refill.
   Repeat on cooldown, hold TRAIT, release/repress, and interrupt with DASH.
2. Boiling: repeat sacrifice through regen expiry, stop/restart, combine item
   regen, and use/refuse Life Tap. Check no unintended stacks or FX spam.
3. Puncture: each rarity, own/teammate/simultaneous kills, cap and no old burst.
4. Reserve: 50 ordinary 2-BLOOD hits fill the 120/130/140/150 pool; check mixed
   gains, spending, overflow, consume-all and ownership/death resets.

Earlier candidates and public release assets are preserved. No new live
confirmation was received. Full Boiling BLEED and Life Tap continuity during
other actions remain open engineering work.
