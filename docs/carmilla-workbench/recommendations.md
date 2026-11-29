# Next rework recommendations — proposals, not shipped

28 November 2026. These follow the approved Crimson/vanilla-Reserve revision.
They do not select values or authorize implementation.

**Updated evaluation context:** the author’s [current build baseline](build-baseline.md)
is DEFENSE + ULTIMATE **10**, SPECIAL **8**, POWER **4**. Bat Master is usually
preferred across all three, and the Blood Lash + Cruel Strike + Mass Punishment
finish dominates late game. Shared sustain, mobility and status buffs could
strengthen that leading route too. Reassess the proposals below against weaker
paths and starter opportunity cost before choosing an implementation. No new
rework is selected by this context update.

The earlier recommendation was to start with **Boiling Blood and Seductive Provocation**. They
can improve ordinary builds before level 10. Heartbreak and Mistress of Pain
are late-game alternatives and cannot repair the level 6–9 dip by themselves.
The current game-reference descriptions were checked against the
[official Carmilla cards](https://buildmaker.ravenswatch.com/api/game-heroes/carmilla?lang=en).
Gameplay interactions below are design proposals, not measured results.

## 1. Boiling Blood: make paying health reliably support a longer fight

Replace the awkward one-second qualification with a consistent response to real
health spent on abilities. While Carmilla is paying health to sustain an ability,
refresh one REGENERATION effect; a successfully paid Life Tap should also qualify.
Start by testing the existing rarity strength rather than simultaneously raising it.

This supports POWER and the health/BLOOD economy across different starters.
It makes the fallback to health less punishing without adding armor, shields or
mobility. Retain reduced healing at night. Refresh duration without repeatedly
resetting the healing tick, never stack one effect per hit, and keep the total
refund below the health paid. Costs must remain meaningful; a self-funding health
loop would undermine the character’s identity.

Known building blocks: existing health-use detection, regeneration application,
and Life Tap’s payment event. The exact shared trigger and refresh behavior need
an implementation audit before claiming this is a simple data-only change.

## 2. Seductive Provocation: make positioning the activation

Keep the existing stationary activation and also activate after a completed
moving DASH, centered on Carmilla’s landing position and facing. Both routes
share the existing six-second cooldown, four-target limit and status durations.
Boss eligibility is already confirmed and should be retained.

This lets a normal defensive/offensive movement set up ATTACK, POWER or SPECIAL.
It improves access to a useful effect instead of adding another movement-speed
buff. A stationary dash must not fire twice. Do not combine this with more
radius, targets or duration in the same experiment: boss VULNERABLE is already
a substantial payoff.

Known building blocks: the existing status application, collector and cooldown.
A reliable completed-dash hook and its interaction with the stationary action
still need wiring and a live check; this trigger is not currently shipped.

## 3. Heartbreak: give Impalement builds a late-game POWER connection

Retain its fourth-ATTACK impale, and explore letting sustained POWER earn a
smaller impale against the orb’s target. Use a shared per-target cooldown so the
channel, explosion and ATTACK cannot produce uncontrolled overlapping procs.
Scale a dedicated damage event from a fraction of base ULTIMATE damage, with a
separate budget for the faster POWER trigger.

This gives late POWER utility in an Impalement build without requiring Blood
Rage or a dedicated POWER damage stack. It makes Heartbreak a distinct alternative
to the Mass Punishment route. Never invoke the full ULTIMATE cast: no copied
BLOOD-spend multiplier, talent-effect inheritance or recursive procs. Existing
40/50/60/70% ATTACK values are not automatically appropriate for repeated orb hits.

The dedicated-damage approach is established by Onslaught. An impale event safely
attached to an orb target, its cooldown scope and its effects need a new audit.

## 4. Mistress of Pain: turn Blood Lash into a resource bridge

Explore replacing the extra-attack-count reward with a modest fixed BLOOD return
from ordinary Blood Lash hits against BLEEDING enemies. Grant it once per swing,
with a finite per-ULTIMATE budget; never multiply it by damage or enemies hit.
Natural whip attacks should earn this benefit, rather than the finisher shortcut.

This connects BLEED setup and ULTIMATE play to the next POWER, DEFENSE or TRAIT
sequence. It gives the talent a job beyond stretching the same attack window,
and does not multiply Mass Punishment’s enormous hit. Test whether the benefit
is useful when already near full BLOOD; do not quietly add overflow damage or
unlimited extra whip charges to compensate.

Existing BLOOD gain and BLEED checks are building blocks. Attribution, ordinary
whip-hit qualification and a per-cast cap need implementation work and testing.

## Hold steady

- **Blood Reserve:** leave vanilla for now, as requested. Capacity/generation and
  stored-BLOOD damage remain archived alternatives, not the next approved change.
- **Onslaught / Puncture:** already substantially reworked. Do not add another
  mechanic while evaluating their present roles.
- **Blood Rage:** the confirmed BLEED reward already repairs one POWER connection.
  Do not treat its old quest or Injection concern as an unresolved defect.

The Cruel Strike × Mass Punishment outlier still needs a separate controlled
comparison. Keep any eventual correction specific to the shortcut interaction;
simply lowering Cruel Strike everywhere risks making its standalone pick worse.
