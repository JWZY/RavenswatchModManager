# Resume the Carmilla rework study

## Current baseline and scope

Read [context.md](context.md) and [rework-context.json](rework-context.json) first.
The user continued on another machine. The current published release is
[Carmilla Rework 0.4.11](https://github.com/JWZY/RavenswatchModManager/releases/tag/carmilla-rework-v0.4.11),
not the old 0.4.3 candidate in this checkout. The full release handoff and asset
metadata are preserved in [evidence/release-0.4.11.json](evidence/release-0.4.11.json).

This session updates and commits the **HTML study and context only**. It does not
sync the mod implementation, build a package, or select new balance changes.
The comparison study was previously pushed on `codex/carmilla-rework-study`;
this work continues on `codex/carmilla-rework-fixes`.

Key corrections to older local notes:

- Blood Rage's completed quest applies **40/50/60/70% of each POWER orb/explosion
  hit as BLEED over five seconds**. The flat 20/25/30/35 proposal is superseded.
- Puncture's BLEED death bursts are implemented, at **2/2.5/3/3.5× base damage**.
- Razor Claws' added attack speed was reverted; its current behavior is vanilla.
- Blood Reserve grants **10/15/20/25% MOVE SPEED above 50% BLOOD**.
- Life Tap has a new input path during POWER in 0.4.11. Animation removal alone
  did not prevent interruption; channel continuity still needs live confirmation.
- Impalement retains BLOOD in Winged Form. Onslaught retains its three-second
  SPECIAL → DASH window and 30/40/50/60% bite fractions; author specifies 15 stagger.
  **Player-confirmed (28 November):** exact rarity scaling and the current DASH
  indicator/recolor. Its color is too pink; the next visual iteration should aim
  for crimson / dark red. This is a design refinement, not a pending validation.
- Seductive Provocation’s boss status application via stationary DASH is
  **player-confirmed by the mod author (28 November 2026)**. It is no longer a
  pending playtest. The moving-dash-end trigger remains unshipped.

Reported playtests are attributed to the release handoff, not independently
verified here. Local builder/test/release files still describe older iterations.
Do not treat the earlier “keep 0.4.3” instruction as current or publish an old build.

## Onslaught color study

Open `#onslaught-look` for an interactive color comparison. The published ZIP’s
material uses `u_color = (1, 0.0039215684, 0.2851672173, 1)` and
`u_color_b = (1, 0.3647058904, 0.7686275244, 1)` — approximately `#FF0149`
and `#FF5DC4`. The icon ramp repeats these colors with `#BB1038` at its low point.
Both the material and icon ramp need attention for a consistent dark-red look.

See [onslaught-visual.md](onslaught-visual.md) and
[evidence/onslaught-0.4.11-visual.json](evidence/onslaught-0.4.11-visual.json).
The browser preview uses exact extracted color data but approximate glow/artwork;
the actual textures and shader are absent. No new palette has been selected or
applied to the mod. Rarity scaling and the existing recolor are confirmed.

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
