# Next-release candidate: 0.4.12

Use `revise_0412.py` for the current candidate; the older builder instructions
below are historical. The input is the revised 0.4.11 ZIP with SHA-256
`386d67fc8df436c3446f1a12bb5f4ead72c77308e6d1645c2f8c461f5caf7b1e`.

```sh
PYTHONPATH=src python -m tools.carmilla_rework.revise_0412 \
  /path/to/carmilla-rework-0.4.11.zip /path/to/carmilla-rework-0.4.12-candidate.zip
```

**Mass Punishment:** No longer gains Cruel Strike's damage bonus; the vanilla
combo-finisher shortcut is retained. This is the author's latest selected
option, replacing the earlier additive-bonus proposal. Ordinary Cruel Strike,
MP's own damage curve, attack budget, area, combo steps and effects are untouched.

The shared Blood Lash damage modifier now reads a pure predicate: Cruel Strike
armed AND the existing MP active-combo-zone event OFF. MP's own damage selector
already uses that event. Only the Cruel modifier's condition changes among
existing gameplay objects. All 13 language banks describe the exception using
the release's existing English-fallback convention.

The separately requested Boiling Blood addition is available with `--boiling`:
the successful Life Tap payment event activates an owned, one-frame gate into
the native regeneration proc, in both the base and Update6 layers. Existing
health cost, input eligibility, cooldown, regeneration strength and normal
health-fuel trigger are unchanged. This option is **not in the default candidate**.

Blood Reserve remains the revised 0.4.11 vanilla capacity behavior. Its future
full-BLOOD TRAIT reset is pending the author's capacity-retention decision and
controller-specific reset wiring. Do not mistake `CLEAR_TRAIT_CD` for a proven
reset of just the transformation controller: Life Tap has another controller in
the same slot. Seductive Provocation remains unchanged.

Validation: `CARMILLA_0411_ZIP=/path/to/revised.zip PYTHONPATH=src python -m pytest
tests/test_carmilla_0412_revision.py`. The 19 cases cover serialized predicate
truth tables, exhaustive existing-object diffs, unchanged shortcut/rarity data,
Life Tap ownership/payment wiring, source/output protection, tooltip coverage,
binary round-trips, entity checks, archive reproducibility and RSMM lint.
No game installation, save or core SDK files are changed. The one known lint
warning concerns the already-shipped private Onslaught material.

The candidate still needs an in-game comparison: normal Cruel Strike with and
without Blood Lash; MP with and without Cruel Strike; repeated DASH/DEFENSE →
finisher shortcuts; all rarities, equal stats. The illustrative Legendary hit
becomes 35 × 5.2 = 182 instead of 35 × 5.2 × 2.75 = 500.5, excluding other
modifiers. This is not a measured damage or full-build DPS result.


---

> Historical iteration. Current 0.4.11 restores Blood Reserve to vanilla +20/25/30/35% maximum BLOOD, packages Crimson for Onslaught, and records Blood Rage’s 40/50/60/70% per-hit BLEED reward as player-confirmed. Use docs/carmilla-workbench/releases/0.4.11.md and tools/carmilla_rework/revise_0411.py for the current package; the recipe below is superseded.

# Carmilla rework authoring tools

This directory contains a deterministic **0.4.3 package builder**, an offline
behavior model, and a read-only data exporter. These scripts are development
tools, not scripts installed by the mod. The builder writes a new data-only ZIP
from the exact reviewed 0.4.2 input; it does not modify that input or a game install.

## Build the 0.4.3 candidate

```sh
python3 tools/carmilla_rework/build_fixes.py \
  --source /Users/javan/Downloads/carmilla-rework \
  --output /Users/javan/Downloads/carmilla-rework-0.4.3-rebuilt.zip \
  --percent 30 40 50 60
```

Use a new output filename. The builder requires the source hashes recorded in
`docs/carmilla-workbench/package-hashes.json`, rejects unexpected input files,
and checks the resulting graph and archive. It retains the original bite while
disabling Onslaught's copied bite effects, corrects dash routing/readiness, and
adds Blood Reserve teardown. The approved damage curve is 30/40/50/60%.
See the [release notes](../../docs/carmilla-workbench/releases/0.4.3.md) for exact
scope, validation, and the gameplay test plan. Seductive Provocation's dash-end
change is still pending. This candidate has not been tested in game.

## Design model and exporter

The agreed design is recorded in [the spec](../../docs/carmilla-rework-spec.md):

- **Seductive Provocation:** activate at the end of DASH; retain its internal cooldown.
- **Blood Reserve:** remove capacity increase; above half of effective maximum
  blood, grant 10/15/20/25% ATTACK speed by rarity.
- **Onslaught:** SPECIAL arms the next DASH to perform the rush, with damage
  calculated as a percentage of SPECIAL's bite. Ordinary ATTACK no longer triggers it.

Onslaught's approved percentages are 30/40/50/60%. The supplied modified package
contains a three-second readiness timer and Blood Reserve readers; a pristine
baseline and complete inherited game data are still needed for full validation.

## Run the offline model

From the repository root, using Python 3.11 or later:

```sh
python tools/carmilla_rework/model.py --seduction-cooldown 6 --onslaught-window 3 --onslaught-percent 30 40 50 60
```

On macOS/Linux, use `python3` if `python` is not installed. These numbers use
the approved curve and timers observed in the supplied package, not measured
runtime timings. The model includes the planned dash-end seduction behavior,
which is not implemented in the 0.4.3 package.
The four percentages are in Common, Rare, Epic, Legendary order. The command prints
a JSON trace showing:

- no speed bonus at 49% or exactly 50% blood; +10% at 51% with Common Blood Reserve;
- SPECIAL → ordinary ATTACK → DASH still executes one empowered dash;
- seduction fires at the dash endpoint;
- the next dash is normal and cannot retrigger seduction during cooldown.

`model.py` can also be imported for other scenarios. `Rules` requires explicit
timings and damage percentages. It knows nothing about the engine: the caller
supplies blood, effective capacity, and a calculated noncritical SPECIAL bite
damage basis. The model applies the Onslaught percentage once. It does not replay
the previous enemy's damage number or double-apply SPECIAL bonuses.

The simulated capacity input must already exclude the old Blood Reserve bonus.
The model itself neither reads nor removes a game modifier. Likewise, a returned
`Seduction` describes where/when a proc is intended; it does not apply debuffs.

## Export the missing data from a game machine

Copy/use this repository checkout on a machine with Ravenswatch. No third-party
Python packages are required for the exporter; it imports the checkout's SDK.
Close the game while collecting so files do not change during the export.

PowerShell, from the repository root:

```powershell
py -3 tools/carmilla_rework/export_data.py --game-dir "C:\Program Files (x86)\Steam\steamapps\common\Ravenswatch" --output "$env:USERPROFILE\Desktop\carmilla-inspection.zip"
```

Replace the game path if installed elsewhere. On Linux:

```sh
python3 tools/carmilla_rework/export_data.py --game-dir "/path/to/Ravenswatch" --output "$HOME/Desktop/carmilla-inspection.zip"
```

Or use an already extracted corpus (the directory containing `EntitySettings`):

```sh
python3 tools/carmilla_rework/export_data.py --corpus "/path/to/uncooked" --app-settings "/path/to/ApplicationSettings.ot" --output "/path/outside/corpus/carmilla-inspection.zip"
```

An explicit corpus is read from that directory; missing files are not silently
filled with bytes from another install. Application settings are optional for
export but needed for the later data-defined stat inspection. Omit both source
options to use the existing corpus/game discovery. An existing ZIP is never
overwritten; choose a new output name for a repeat export.

The ZIP contains:

| Member | Purpose |
|---|---|
| `inspection.json` | File hashes, separate entity layers, named fields, references, incoming links, candidate components, and missing/undecoded inputs. |
| `corpus/` | Selected Carmilla entities/definitions/text, shared hero/character entities, and recursively discovered parent entities. |
| `application_settings/ApplicationSettings.ot` | Data-defined stat declarations, when available. |
| `README.txt` | How to interpret the bundle. |

Install reads prefer `.rsmm.bak` originals. Each file records whether a backup
was used; a backup may predate an update, so hashes must be checked before building.
Update layers remain separate, including explicit override identities. Keyword
matches are discovery leads, **not verified gameplay bindings**. References to
external scopes are listed rather than silently treated as resolved. This is not
a complete export of every dependency or a recreation of the engine's effective graph.

The exporter reads no saves, starts no process in the game, calls no apply command,
and writes only the new research ZIP outside the game/corpus/repo data/mods folders.
It does not include the game executable or textures. Do not install or publish the
ZIP as a mod; it is input for further inspection.

Exit codes:

- **0:** selected data collected, still unverified against gameplay.
- **1:** ZIP created, but missing inputs or decoding warnings need inspection.
- **2:** export could not complete; read the error. No ZIP is created when source
  assets are missing. An existing output remains untouched.

## What is tested

The full focused suite has **57 passing cases** with the reviewed package:

```sh
CARMILLA_REWORK_SOURCE=/Users/javan/Downloads/carmilla-rework PYTHONPATH=src \
  python3 -m pytest -q tests/test_carmilla_rework_build.py \
  tests/test_carmilla_rework_model.py tests/test_carmilla_rework_inspect.py
```

Behavior cases cover all four speed tiers, strict threshold/changed capacity,
repeated threshold crossings, ownership loss, cooldown boundaries, cancellation,
duplicate/stale completion, death/revive, new-run reset, readiness expiry/refresh,
and SPECIAL-percentage damage. Export cases use synthetic cooked entities and
temporary game folders to check decoding, inheritance, update layers, backup
selection, raw hashes, malformed inputs, output protection, and exclusion of saves.
Both scripts are exercised directly outside the repository working directory.

The 18 builder cases check the approved curve, source/output protection, actual
edited graph, unchanged bite/Puncture data, readiness/callback regressions, and
repeatable data-only packaging. Integration cases skip unless the source variable
is set. The remaining 39 cases validate the model and exporter. None of these
tests proves that state transitions, blood readers or attacks work in game.

## Draft card wording

Seductive Provocation remains draft wording; the 0.4.3 package includes English
fallback descriptions for Blood Reserve and Onslaught:

- **Seductive Provocation:** “At the end of DASH, trigger Seductive Provocation
  if its cooldown is ready.” Retain the current card's targets, status durations,
  and cooldown details after reading its active text bank.
- **Blood Reserve:** “While BLOOD is above 50% of maximum, ATTACK speed increases
  by 10/15/20/25%.” Remove the capacity-increase sentence.
- **Onslaught:** “After SPECIAL, the next DASH within 3 seconds rushes forward,
  dealing 30/40/50/60% of SPECIAL's base bite damage. Does not apply bite talent
  effects.” The package uses game text tokens for the hero and rarity values.

## Remaining work

1. Trace the effective dash-completion path, talent-owned gate, and seduction
   cooldown in Carmilla's base/update layers.
2. Verify the supplied Blood Reserve readers and modifier lifetime against the
   current game, including upgrades and death/revival.
3. Playtest Onslaught damage, absence of copied bite effects, dash selection and
   readiness. Generic SPECIAL-category listeners remain unverified.
4. Obtain matching pristine assets and replace full cooked overrides with
   version-checked patches where the SDK supports that path.
5. Playtest individual talents and their combinations, then verify restoration.
   Multiplayer requires its own validation.

Do not replace these steps with guessed component names, literal engine addresses,
or a mock test presented as a gameplay test.
