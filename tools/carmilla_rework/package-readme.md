> Historical iteration. Current 0.4.11 restores Blood Reserve to vanilla +20/25/30/35% maximum BLOOD, packages Crimson for Onslaught, and records Blood Rage’s 40/50/60/70% per-hit BLEED reward as player-confirmed. Use docs/carmilla-workbench/releases/0.4.11.md and tools/carmilla_rework/revise_0411.py for the current package; the recipe below is superseded.

# Carmilla Rework 0.4.3 — test candidate

Original mod by Arch. Engineering revision of the supplied 0.4.2 package.
This package changes Blood Reserve and Onslaught. It contains cooked data and
a manifest, with no executable mod scripts.

## Onslaught

- SPECIAL arms the existing three-second window. The next directional DASH
  selects the rush in normal or Winged Form, including with Puncture equipped.
- The rush consumes readiness when its selected clip starts. Ordinary ATTACK
  and Blood Lash ATTACK no longer consume it. Losing the talent clears readiness.
- Damage is **{{PERCENTAGES}}%** of the base SPECIAL bite damage for
  Common/Rare/Epic/Legendary. It uses the base bite multiplier, the hero's damage,
  and the SPECIAL damage category. It does not replay the previous bite's final
  damage, distance bonus, critical result, or target-specific effects.
- The five copied damage-effect entries are disabled on this rush only. They
  cannot dispatch bleed tracking, Sadism, Go for the Throat, Injection, or
  Victimization from that copied list. Bite hit/kill callbacks are removed, so
  the rush does not set the bite's hit/kill flags or deliberately award Life
  Essence credit. Its impact event contains only visual/audio feedback.
- Ordinary engine critical/armor/damage rules still apply. Engine-wide item or
  SPECIAL-category listeners have not been tested; this is not a guarantee that
  all generic on-hit systems ignore the rush.
- Puncture's own dash-state blood-gain path is preserved. It is independent of
  the removed bite callbacks and still requires Puncture to be owned.

## Blood Reserve

- Replaces maximum-BLOOD capacity with **10/15/20/25% ATTACK speed** while blood
  is strictly above 50% of effective maximum. Exactly 50% does not qualify.
- Keeps the supplied rarity values, threshold, and ownership wiring.
- Adds explicit removal of the attack-speed state when the rebuilt talent
  state exits, preventing an event-created bonus from outliving its owner.

## Install and test

Import this ZIP in RSMM with the game closed. Replace the older `carmilla-rework`
package, enable it in the active profile, and choose Launch Modded.
Use solo/private games. Other full replacements of either Carmilla entity can
conflict with these files. Use RSMM's normal disable/restore flow to undo it.

First test SPECIAL → DASH in both forms, with Puncture off/on. Then insert an
ordinary ATTACK or Blood Lash ATTACK before DASH, and test another DASH without
rearming. Check readiness expiration after three seconds.

With Injection, Victimization, Go for the Throat, and Life Essence, verify that
the rush itself adds no seed, mark, distance bonus, or bite kill credit. Compare
damage at fixed stats against an unmodified, noncritical bite without those
talent bonuses. Test Blood Reserve at 49%, 50%, and 51% blood and after talent
removal/death/revival. Test host/peer behavior separately before multiplayer use.

## Verification and limits

`validation.json` records input/output hashes, disabled effects, the 16 structural
dash-selection cases, and the SDK's change-relative checks. The cooked entities
round-trip exactly after the edits. These are static checks, not gameplay proof.
Missing inherited game assets prevent certification of the complete graph.

The Onslaught card is updated in all 13 supplied text banks. Both modified cards
use **English fallback text**, not completed translations. The manifest carries
the same Onslaught wording so rebuilding card text does not restore the old copy.

Seductive Provocation keeps its existing directionless-dash behavior and
cooldown. The earlier dash-end redesign is separate work, not included here.
The original 0.4.2 source folder was left unchanged. The deterministic authoring
recipe is `tools/carmilla_rework/build_fixes.py` in the development repository;
it is deliberately not shipped as a mod script.
