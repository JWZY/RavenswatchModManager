# Carmilla kit study

Local research and talent-ranking workbench, updated 28 November 2026. Ranking changes are stored in the browser; this website does not modify the mod or game.

To pick up this work later, read [RESUME.md](RESUME.md). Selected source snapshots and the final comparison screenshots are preserved in `evidence/`.

Run from the repository root:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory docs/carmilla-workbench
```

Open http://127.0.0.1:8765/. The page needs HTTP because it loads the local JSON inventories. All page assets are local; external links open only on request. Talent comparison is the landing page.

- `rework-context.json`: current 0.4.11 release summary, four design goals, community reports and sixteen ideas.
- `evidence/release-0.4.11.json`: pinned GitHub release handoff and asset metadata.
- `context.js` / `context.css`: release and design discussion rendering, separate from the historical inventory.
- `research.json`: 26 November snapshot of 26 selectable talents, original component locations, 0.4.2 review findings and earlier feedback.
- `context.md`: durable session context, source boundaries, open questions.
- `review.md`: package review and test matrix.
- `evidence.txt`: decoded field index and selected owned subobject references.
- `package-hashes.json`: SHA-256 hashes of the supplied files.
- `fonts/`: Newsreader and DM Sans from Google Fonts, with their OFL licenses.

The rendered inventory deliberately distinguishes internal group, acquisition tier, trigger, effect, and dependency. The 26 November game reference comes from published card data; the separate current-release page describes 0.4.11. Supplied binaries are modified and lack a pristine baseline, so unchanged behavior cannot be certified by diff.

## Rework context

- `/#builds`: three identified screenshot builds, the author’s 10 / 8 / 4 ratings,
  and pictured versus currently preferred starters/finishers.
- `/#direction`: qualitative power curve, four goals, identity and deliberate limitations.
- `/#review`: current release behavior and reported verification, with the old 0.4.2 inspection collapsed underneath.
- `/#feedback`: the Cruel Strike × Mass Punishment discussion and sixteen ideas grouped by theme. Quotes, estimates, alternative proposals and implemented behavior stay distinct.
- `/#inventory`: historical game reference and 0.4.2 package details, not a current-mod inventory.

The release handoff reflects work from another machine. The approved revision is documented in
[releases/0.4.11.md](releases/0.4.11.md), with a hash-pinned archive revision tool.
Historical builders remain separate. Rankings, game-reference datasets and mod files
are not changed by the context pages.

## Comparison pages

- `/#carmilla-tiers`: all 26 Carmilla talents in a matrix with S/A/B/C/D/Unranked rows and ATK/PWR/TRT/DSH/SPL/DEF/ULT/Passive columns. Ability buckets come from the game-reference comparison; no ranks are preassigned. Talents spanning abilities appear in each relevant column, with one linked rank across all copies. Drag a talent or select it and choose a tier; keyboard users can select a talent then press S/A/B/C/D/U. Rankings persist in browser storage. Undo includes resets, within the current page session. The seven Carmilla rework priorities retain red names and text labels.
- `tiers.js`: independent board loading, placement, validated local storage, undo and reset. No rankings are preassigned or shared with the comparison map.
- `/#base-kits`: eight aligned ability slots for Carmilla, Scarlet, and Aladdin. Compare both Carmilla forms and both Scarlet forms, or narrow to one slot/form. Aladdin’s wishes are explicitly separate from ordinary ability casts.
- `/#talent-map`: one simple table containing all 78 talents across Carmilla, Scarlet, and Aladdin. Rows group Dash, Attack, Power, Special, Defense, Trait, both Ultimates, and General & resources. Talents repeat under each direct trigger, affected ability, or explicit scaling connection.
- `base-kits.json`: base ability map and source references. This is a functional map, not a complete damage/cooldown table.
- `talent-atlas.json`: published talent identities with curated behavior/resource classifications and official source IDs.
- `focus.js`: the ten user-selected rework priorities. Their names remain red in the comparison. Carmilla’s detailed inventory also retains its focus filter.
- `talent-groups.json`: explicit section assignments for all 78 talents and short annotations for ambiguous connections.
- `atlas.js`: independent loading and rendering of the base kits and simple talent table.

“No added cost” does not mean the triggering action is free. Passive behavior, resource generation/spending, and resource conditions are separate axes. New talent effects do not imply that all other effects on that ability are inherited. Source limits are kept on the pages and beside expanded talent details.

The Working read and Sources & session notes pages were removed at the user’s request. Existing source citations stay beside the relevant talent and comparison content. Old links to the removed pages resolve to Talent comparison.

## Context-update verification · 28 November 2026

Checked at 1440×1000 and 390×844: all eight routes, four goals, eight release
entries, sixteen ideas, exact supplied quotes, disclosure controls and mobile
page width. Existing comparison and tier-board loading passed; navigation kept
stored rankings unchanged. JavaScript syntax and whitespace checks passed.
This verifies the website, not gameplay claims in the release handoff.

## Current revision · 28 November 2026

Onslaught now uses the approved Crimson palette in its glow and icon animation.
The color-study page is removed. Blood Reserve is vanilla +20/25/30/35% maximum
BLOOD again; no movement-speed bonus remains. Blood Rage’s quest and BLEED reward
are player-confirmed, with gameplay data preserved. Version remains 0.4.11.
See [revision checks](releases/0.4.11-checks.json) and
[rendering values](onslaught-visual.md). Historical inventories stay historical.

## Current build baseline · 28 November 2026

`build-baseline.json` / `build-baseline.md` record the author’s base-game references:
DEFENSE + ULTIMATE 10, SPECIAL 8, POWER 4. `builds.js` renders the comparison and
30 labeled pictured slots. All 19 unique icons are local copies matched to the
official card data; source screenshots, crops and icon metadata live in
`evidence/build-baseline/`. Ratings are author assessments, separate from mod
verification and individual S/A/B/C/D ranks. Earlier proposals remain unselected.
