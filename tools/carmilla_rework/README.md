# Next-release candidate: 0.4.12

## Latest playtest repair — 30 November 2026

The author reported **zero Puncture BLOOD at every rarity** and **Life Tap still
interrupting POWER** in the finisher release. Other changes were reported to
look good; this is not a detailed test result for every edge case.

Puncture now clones Carmilla's native integer rarity selector, with 7/10/13/16
integer values, and routes gain through its one-frame kill event. The old float
selector / integer reader mismatch and manually cleared routing flag are gone.
The repair is package-checked and needs a live retest. Mass Punishment's in-game
description is restored to the source's vanilla wording in all 13 languages.

**Life Tap remains UNFIXED:** see [LT-POWER-01](LIFE_TAP_POWER_HANDOFF.md).
Native Kintaro / Mad Hat item activation data is needed to resolve controller
interruption without guessing undocumented switches or breaking TRAIT's UI.
The repair ZIP is separate from the published finisher package until this work
is complete; keep version 0.4.12.

## Latest direction — capacity and generation

Blood Reserve now preserves native capacity ownership and grants **+20/30/40/50%
maximum BLOOD and generation**. The TRAIT-reset experiment and BR-READY-01 are
superseded. Cruel Strike's card is vanilla in all 13 languages; the MP-only
bonus exclusion remains in gameplay. The Puncture integer repair is included.

**Boiling Blood is unfinished:** the requested refresh and 20% direct-hit BLEED
while any REGENERATION is active are recorded in
[BB-REGEN-01](BOILING_BLOOD_HANDOFF.md). No guessed status getter, partial ability
coverage or misleading card text is shipped. Its default behavior stays native.

The new local candidate is `carmilla-rework-0.4.12-reserve-capacity.zip`; it is
separate from the publicly released finisher build and still needs a live test.

Build from the hash-pinned revised 0.4.11 ZIP. No game installation or save files
are changed; authoring scripts are never included in the mod.

```sh
PYTHONPATH=src python -m tools.carmilla_rework.revise_0412 \
  /path/to/carmilla-rework-0.4.11.zip /path/to/carmilla-rework-0.4.12.zip
```

The default package now includes:

- **Tearing:** Normal claw finisher gains 25% damage, BLOOD and stagger: **30 / 5 / 10**
  from **24 / 4 / 8** at the level-1 baseline. Its damage bonus is +400% instead
  of +300%, giving 5× a regular hit. First four hits and ultimate values stay
  unchanged; native ability-card formulas follow the new values.

- **Onslaught:** Arming window increased from **3 to 6 seconds**. The existing
  timer still owns the armed flag used by DASH and its indicator. Only duration
  changes; damage, reset/consumption, effects and UI wiring are preserved.
- **Puncture:** Each kill grants **7/10/13/16 BLOOD**. Replaces the BLEED death
  explosions; no BLEED condition. Uses a self-only ENEMY_KILLED listener while
  owned, its native one-frame event, and the capped BLOOD gain sequence.
  The gain values use a native integer rarity selector. Six explosion-marker
  applications are disabled; their BLEED effects are unchanged. The old generic
  Ignite explosion-damage override is detached.
- **Blood Reserve:** +20/30/40/50% maximum BLOOD and generation. Central gain
  scaling covers every native source, including Puncture, SPECIAL and Life Tap.
  Integer hundredths carry fractional gains between events: Common normal hits
  average 2.4 BLOOD instead of losing the fraction on every hit. Carry clears
  at full capacity, consume-all (including deathdoor), acquisition and removal.
  Existing costs, healing calculation, form timing and cooldowns are preserved.
- **Mass Punishment:** Excludes Cruel Strike’s damage bonus only during MP;
  the vanilla finisher shortcut and ordinary Cruel bonus remain. MP’s own
  damage, area, effects, attack budget and combo steps remain unchanged.

`--boiling` separately adds the successful-Life-Tap-payment trigger into owned
Boiling Blood regeneration. It remains **excluded from the default ZIP**.
Seductive Provocation and all other 0.4.11 behavior remain unchanged.

Three talent descriptions update across 13 language banks using the existing
English fallback. No new Lua, SDK changes, engine addresses or runtime scripts.
Cruel Strike and Mass Punishment retain their original translated descriptions.

Validation uses `CARMILLA_0411_ZIP=/path/to/revised.zip PYTHONPATH=src python -m
pytest tests/test_carmilla_0412_revision.py`. **39 focused cases passed**, covering
serialized conditions and curves, fractional accumulation, ownership/lifecycle,
integer gain routing, native
BLOOD clamp preservation, removed explosions, separate Life Tap cooldown data,
exact existing-object/member diffs, binary round-trips, tooltips, reproducible
archives and input/output protection. RSMM lint: **0 errors, 1 inherited warning**
for the private Onslaught material. The tests do not execute the game engine.

See [candidate notes and live checklist](../../docs/carmilla-workbench/releases/0.4.12.md).
0.4.12 is published as a prerelease for playtesting; 0.4.11 remains the stable baseline.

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
