# BB-REGEN-01 — approved, not implemented

Latest author decision, 30 November 2026: Boiling Blood should refresh
REGENERATION and, while **any source of REGENERATION** is active, make abilities
apply **20% of each direct hit's damage as total BLEED over five seconds**.
The talent must be owned. This is not restricted to Boiling Blood's own regen.
BLEED ticks, other status ticks, props and self-damage must not trigger it.

## Current candidate

The default 0.4.12 capacity/generation candidate leaves Boiling Blood's native
behavior and card unchanged. It does not advertise or partially enable this
new behavior. `--boiling` is the older, separate experimental paid-Life-Tap
trigger only; it does **not** implement BB-REGEN-01. Do not mistake that flag
or its tests for completion of this request.

## Evidence present

The pinned 0.4.11 archive has Carmilla, Update6 and POWER orb entities, plus
partial UI data. `resource_rework.py` and `revise_0412.py` author the candidate.

- `Skill Passive Life Use Regen` is native talent ownership.
- `State Blood Use Consuming Health` runs `Blood Use Consuming Health
  Chronometer` and `Skill Passive Life Use Regen Proc Tester`.
- The native tester requires ownership and one second of health consumption.
- `Event Skill Passive Life Use Regen Proc` activates the native modifier and
  FX, and deactivates its tester for that health-consumption episode.
- `Skill Passive Life Use Regen Modifier` writes the Regeneration stat key
  `0x16ede058`, with duration **0**, and amount **3/4/5/6 × 100**. It is not
  demonstrated to be a conventional duration buff. Removing tester shutdown
  could add regeneration every frame; repeating once a second could stack
  rather than refresh. Neither is a justified implementation of refresh.
- The stat key is mapped, but that alone does not establish a valid native
  Character Controller value accessor for active regeneration. A local timer
  triggered by Boiling would miss item/teammate sources and early removal.
- Native BLEED damage subobjects and five-second modifiers are available in
  Carmilla and the orb; Blood Rage is the player-confirmed reference. Its
  amount uses damage formulas, not a demonstrated final-hit-damage accessor.

## Needed from the game-data machine

1. Character_Common, Hero_Common and their update layers: find a native test
   for active REGENERATION, including external sources and expiry/removal.
2. Native regeneration application/refresh examples, including items: verify
   whether repeat application replaces, extends, tops up or stacks. Refresh
   must preserve other sources and must not create unlimited regeneration.
3. Carmilla's spawned hit entities: Impalement pikes, Aggressive Flock bats,
   Injection explosions and any other ability damage outside the supplied
   base/orb files. A base-only patch cannot truthfully cover all abilities.
4. A native per-hit amount source or demonstrated damage-formula equivalent,
   with a clear rule for critical hits, damage bonuses and mitigation. Keep
   Boiling's BLEED independent of Blood Rage; exclude status recursion.

Use the read-only `export_data.py` corpus/export workflow described in README.
The game executable may be needed for unresolved accessor/refresh semantics;
do not ship guessed accessors, literal engine addresses or raw-memory Lua.

## Acceptance cases

- Unowned: no new BLEED even with regeneration from an item or teammate.
- Owned: native Boiling regen, item regen and teammate regen each enable it;
  no regen, expiry and removal each disable it immediately.
- Repeated qualifying health consumption refreshes without per-frame growth;
  stopping consumption leaves ordinary expiry/consumption behavior.
- A 100-damage qualifying hit applies **20 total** BLEED over five seconds.
  All direct ability paths work, including spawned hits and Onslaught.
- BLEED/status ticks and health payments never recursively apply BLEED.
- Existing Blood Rage and Razor Claws behavior remains independent.
- Check stacked/overlapping regen sources, target death, talent loss, death,
  revive and co-op ownership. Keep evidence status untested until played.

Life Tap interrupting POWER is a separate known failure: see
[LT-POWER-01](LIFE_TAP_POWER_HANDOFF.md).
