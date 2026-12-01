# Resume the Carmilla rework study

## Latest state — 30 November 2026

Start with [0.4.12](releases/0.4.12.md). The author tested the finisher release:
Puncture granted zero BLOOD at every rarity; Life Tap still interrupted POWER.
Other changes were reported to look good. A separate local Puncture repair
candidate fixes integer gain wiring and restores vanilla Mass Punishment text;
45 package checks pass, live retest pending. Life Tap is explicitly UNFIXED in
[LT-POWER-01](../../tools/carmilla_rework/LIFE_TAP_POWER_HANDOFF.md), pending
native activation references. Blood Reserve's ready-TRAIT guard is also unfinished.
All 26 current talent descriptions are in the [description review](releases/0.4.12-in-game-descriptions.md).
The older baseline sections below are historical, not current implementation status.

## Current baseline and scope

Read [context.md](context.md), [build-baseline.md](build-baseline.md) and
[rework-context.json](rework-context.json) first.
The user continued on another machine. The current published release is
[Carmilla Rework 0.4.11](https://github.com/JWZY/RavenswatchModManager/releases/tag/carmilla-rework-v0.4.11),
not the old 0.4.3 candidate in this checkout. The full release handoff and asset
metadata are preserved in [evidence/release-0.4.11.json](evidence/release-0.4.11.json).

The latest authorized revision applies Crimson, restores vanilla Blood Reserve,
removes the color-study page and records Blood Rage as player-confirmed. Version
remains 0.4.11. Further reworks are recommendations only.
The comparison study was previously pushed on `codex/carmilla-rework-study`;
this work continues on `codex/carmilla-rework-fixes`.

Key corrections to older local notes:

- Blood Rage's completed quest applies **40/50/60/70% of each POWER orb/explosion
  hit as BLEED over five seconds**. The flat 20/25/30/35 proposal is superseded. The author confirmed quest
  progression, completion and BLEED behavior correct on 28 November.
- Puncture's BLEED death bursts are implemented, at **2/2.5/3/3.5× base damage**.
- Razor Claws' added attack speed was reverted; its current behavior is vanilla.
- Blood Reserve is restored to vanilla **+20/25/30/35% maximum BLOOD**. The
  movement-speed bonus is removed.
- Life Tap has a new input path during POWER in 0.4.11. Animation removal alone
  did not prevent interruption; channel continuity still needs live confirmation.
- Impalement retains BLOOD in Winged Form. Onslaught retains its three-second
  SPECIAL → DASH window and 30/40/50/60% bite fractions; author specifies 15 stagger.
  **Player-confirmed (28 November):** exact rarity scaling and the current DASH
  indicator/recolor. The approved Crimson palette is now packaged in both glow
  and icon: **#B00924 / #E32636 / #650719**. New colors are package-checked;
  this revision has no separate in-game playtest.
- Seductive Provocation’s boss status application via stationary DASH is
  **player-confirmed by the mod author (28 November 2026)**. It is no longer a
  pending playtest. The moving-dash-end trigger remains unshipped.

Reported playtests are attributed to the release handoff, not independently
verified here. Local builder/test/release files still describe older iterations.
Do not treat the earlier “keep 0.4.3” instruction as current or publish an old build.

## Reproducing the current package

Use [revision notes](releases/0.4.11.md) and
[`revise_0411.py`](../../tools/carmilla_rework/revise_0411.py) with the hash-pinned
original published ZIP. Do not run the historical 0.4.3 builder for this release.
The revised package is `/Users/javan/Downloads/carmilla-rework-0.4.11.zip`.
See [onslaught-visual.md](onslaught-visual.md) for the applied colors and exact asset
references. The color-study page and its scripts/styles are removed; its old
route redirects to Current release. Do not revive it unless requested.

## Build baseline before the next rework

The author’s current base-game assessments are **DEFENSE + ULTIMATE 10/10,
SPECIAL 8/10, POWER 4/10**. `#builds` labels every icon in three supplied screenshots
and separates pictured picks from current preferences. Bat Master is the preferred
starter across paths for traversal/scouting/stealing. The dominant Blood Lash +
Cruel Strike + Mass Punishment finish can trivialize the final third; the older
POWER screenshot uses Impalement before its nerf, according to the author.

Keep vanilla Blood Rage’s weak assessment separate from the mod’s confirmed
BLEED reward. These scores do not measure the reworked builds. The earlier
recommendations now need checking against this baseline, especially whether
shared buffs disproportionately help the already safe DEFENSE + ULTIMATE route.
No new balance change is selected. All seven red Carmilla targets are absent
from these three examples; do not turn that fact into automatic tier rankings.

## Continue the working session

Open http://127.0.0.1:8765/#direction for goals, identity and constraints.
`#review` presents the current release; `#feedback` holds the community discussion
and sixteen ideas across five themes. The user's four goals are to reduce
outliers, smooth the curve without Cruel Strike + Mass Punishment, keep uninvested
POWER useful late, and preserve deliberate weaknesses. All community suggestions
remain proposals unless explicitly identified as already in the release.

From the repository root, if the existing server is not running:

```sh
python3 -m http.server 8765 --bind 127.0.0.1 --directory docs/carmilla-workbench
```

The default landing page is still `#talent-map`: all 78 talents in one comparison
table. `#base-kits` aligns eight ability slots. `#inventory` is the detailed game
reference / 0.4.2 archive, clearly distinguished from the current release.
`#carmilla-tiers` keeps all 26 talents in S/A/B/C/D/Unranked rows and ability columns.
Rankings save in this browser under `carmilla-tier-list-v1`; do not clear or migrate
that storage for context edits. No balance ranking is preselected.

User grouping overrides: Heartbreak, Mistress of Pain and Mass Punishment are
ULT-only; Cruel Strike is DSH-only; Injection is SPL-only. Preserve rework-focus
red names and linked rankings for overlapping talents.

The Working read and Sources/session-notes pages stay removed. The resolved
Life Tap / Angel and Demon / Gust interaction remains closed. Version-matching
work remains deferred; neither is a recurring next step.

## Evidence and historical material

- `rework-context.json` and `evidence/release-0.4.11.json`: latest organized context
  and its release source. Original community dates/link were not supplied.
- `research.json`, `talent-atlas.json`, `base-kits.json`: 26 November inventories,
  not silently updated to the mod release.
- `talent-groups.json`: shared grouping map with the user's overrides.
- `review.md`, `evidence.txt`, `package-hashes.json`, older release notes and decoded
  snapshots: historical 0.4.2 input / local candidate evidence.
- `context.md`: latest source-of-truth section followed by explicitly historical
  session records, retained so older choices remain understandable.

The original supplied package at `/Users/javan/Downloads/carmilla-rework/` is not
included in this branch. No game installation or saves were changed in this session.
