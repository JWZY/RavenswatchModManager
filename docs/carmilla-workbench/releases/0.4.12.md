# Current 0.4.12 capacity/generation candidate

Updated 30 November 2026. **Local candidate, not uploaded as a release.** The
public prerelease still contains the earlier finisher build. Version remains 0.4.12.

- **Cruel Strike:** Vanilla description restored in every language. Its gameplay
  bonus still excludes Mass Punishment; the native shortcut stays.
- **Blood Reserve:** Maximum BLOOD and BLOOD generation increased by 20/30/40/50%. Native capacity behavior is retained; the TRAIT-reset rework is removed.
  Fractions accumulate between gains so a larger pool takes the same number of
  refill attacks. No fractional overflow is banked at full capacity; consuming all
  BLOOD or changing talent ownership clears it. Healing and costs are unchanged.
- **Puncture:** Repair for the reported zero-BLOOD failure included. It needs a
  live retest, including simultaneous kills and co-op credit.
- **Boiling Blood:** Approved, not implemented: refresh regeneration; while any source of REGENERATION is active and Boiling Blood is owned, direct ability hits apply 20% total hit damage as BLEED over five seconds.
  Native status detection/refresh semantics and complete spawned-hit coverage
  are missing here. Default behavior and card remain native.
- **Life Tap:** POWER interruption was player-reported and remains unfixed.
  Animation removal and uninterrupted channeling are separate outcomes.

**39 focused tests passed.** Package lint: 0 errors, 1 inherited material warning.
Tests cover serialized gain arithmetic and order, fractional carry, all rarities,
full-meter overflow, consume-all/deathdoor/ownership resets, preserved unrelated
objects, native card wording and reproducible archives. They do not run the game.

File: `carmilla-rework-0.4.12-reserve-capacity.zip`
SHA-256: `7757bb57d9d3de16616de0d2743134bf7668c8070eb85d07d4b49925fa78525f`

[Boiling Blood handoff](https://github.com/JWZY/RavenswatchModManager/blob/codex/carmilla-0.4.12/tools/carmilla_rework/BOILING_BLOOD_HANDOFF.md) ·
[Life Tap handoff](https://github.com/JWZY/RavenswatchModManager/blob/codex/carmilla-0.4.12/tools/carmilla_rework/LIFE_TAP_POWER_HANDOFF.md) ·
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


## Next live checks

1. Reserve at each rarity: 50 ordinary 2-BLOOD hits fill a 120/130/140/150 pool;
   the displayed whole-number increments vary because fractions are retained.
   Also check finisher, SPECIAL, Life Tap, Puncture, spending, full pool and death.
2. Puncture: all rarities, own/teammate kills, simultaneous kills, cap and no old burst.
3. Keep Life Tap’s POWER interruption and Boiling’s new behavior unfinished until
   native data and playtests resolve them. Do not substitute a timer for any-source regen.

Earlier dated files and original quotes preserve past decisions; this candidate
supersedes the Reserve reset design and its readiness follow-up.
