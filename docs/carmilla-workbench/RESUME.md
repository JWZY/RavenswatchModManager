# Resume the Carmilla rework study

The comparison study was saved and pushed on `codex/carmilla-rework-study` at `7ab760a9` on 26 November 2026. Engineering fixes continue on `codex/carmilla-rework-fixes`.

## Current focus

Open http://127.0.0.1:8765/#carmilla-tiers for the Carmilla-only tier matrix: S/A/B/C/D/Unranked rows and ability-bucket columns. Ability tags replace acquisition labels; overlapping talents appear in multiple columns with linked rankings. All 26 talents start unranked; placements save in this browser and can be undone or reset. No balance ranking has been chosen for the user.

The resolved TRAIT interaction has been removed from active concerns. Version-matching work is deferred; do not make either a recurring next step.

## Latest deliverable

`/Users/javan/Downloads/carmilla-rework-0.4.3.zip` is a data-only test candidate.
Read [0.4.3 release notes](releases/0.4.3.md) first for changes, the build recipe,
validation and gameplay checks. Onslaught now uses the user-approved
30/40/50/60% base-bite fractions with the copied bite effects removed. Dash
routing, readiness cleanup and Blood Reserve cleanup were also corrected.
57 automated tests passed; package lint reports no errors or warnings.
In-game behavior remains unverified. Seductive Provocation's dash-end redesign
is still pending. The supplied 0.4.2 folder remains unchanged.

## Start here

The study deliverable is a simple comparison table: all 78 talents from Carmilla, Scarlet, and Aladdin, with one hero per column and sections for Dash, Attack, Power, Special, Defense, Trait, both Ultimates, and General & resources. Talents repeat under each direct trigger, affected ability, or explicit scaling connection.

From the repository root:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory docs/carmilla-workbench
```

Open http://127.0.0.1:8765/#talent-map . If the existing local server is still running, use that URL directly.

The Working read and Sources & session notes pages were removed at the user's request. The remaining pages are Carmilla tiers, Talent comparison, Base kits, Carmilla details, Your mod, Build connections, and Player feedback.

## Current direction

First rework priorities, shown in red: Heartbreak, Mistress of Pain, Boiling Blood, Blood Reserve, Onslaught, Seductive Provocation, Puncture, Dream Scimitars, Sand Vortex, and Spinning Strikes.

Previously agreed behavior:

- Seductive Provocation should trigger at the end of DASH and retain the existing cooldown.
- Blood Reserve should replace capacity with 10/15/20/25% attack speed while blood is strictly above 50% of effective maximum.
- Onslaught should be armed by SPECIAL, trigger through DASH, and deal 30/40/50/60% of SPECIAL's base bite damage without copying its talent effects. These percentages are explicitly approved and applied in 0.4.3.

The comparison table uses the published game reference; modified Onslaught behavior is described in the package review and release notes rather than mixed into that baseline.

## Read in this order

1. `context.md`: decisions, player feedback, findings, uncertainty, and the sequence of UI requests.
2. `review.md`: the supplied Carmilla 0.4.2 package review and required gameplay checks.
3. `research.json`, `talent-atlas.json`, and `base-kits.json`: the detailed inventories.
4. `talent-groups.json`: explicit grouping for the simple comparison table.
5. `../../docs/carmilla-rework-spec.md` and `../../docs/carmilla-rework-feasibility.md`: earlier design and feasibility context; these predate receipt of the modified package.
6. `../../tools/carmilla_rework/README.md`: deterministic package builder, offline behavior model and read-only exporter. The tooling stays in the repository; only the generated data package is installable.

## Preserved evidence

`evidence/` contains the decoded supplied Carmilla base/Update6 graphs, link-check results, English text, official hero snapshots, current UI screenshots, and the comparison-check report. `evidence/sha256.json` records their hashes. These are copies of the session's selected `.artifacts/carmilla-review/` files; scratch bundles and redundant screenshots are omitted.

The supplied original mod remains at `/Users/javan/Downloads/carmilla-rework/` on this machine and is not included in the branch. Its file hashes are recorded in `package-hashes.json`. Decoded snapshots are from that modified package, not a pristine game baseline.

Gameplay, exact effect inheritance, multiplayer behavior, and installation/restoration have not been validated. The official cards establish published intent; the group assignments are analysis. Retain those distinctions when continuing.
