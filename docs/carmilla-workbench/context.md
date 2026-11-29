# Carmilla working context — updated 28 November 2026

## Current source of truth: published 0.4.11

The user continued development on another machine and supplied the latest release,
design goals and a community conversation. The prior release revision applied
the approved Crimson palette, removed its study page, restored vanilla Blood
Reserve and recorded Blood Rage as confirmed.
The latest follow-up records the author’s three current build paths and ratings.
Further talent reworks remain recommendations only.

Current release: [Carmilla Rework 0.4.11](https://github.com/JWZY/RavenswatchModManager/releases/tag/carmilla-rework-v0.4.11),
tag `carmilla-rework-v0.4.11`, commit `0dfc639faba4e55bc72174ca16f6033976f013af`.
Published 28 November in America/Toronto (29 November UTC). The GitHub release
handoff is preserved in [evidence/release-0.4.11.json](evidence/release-0.4.11.json).
Release claims and player reports have not been independently replayed here.

The latest release supersedes the local 0.4.3 candidate below:

- Impalement consumes no BLOOD in Winged Form, with existing blood-based damage scaling retained.
- Life Tap's activation animation is removed. 0.4.11 adds a mapped TRAIT press
  during POWER; preserving the same channel still needs a live check.
- Seductive Provocation's stationary DASH activation can affect bosses.
  **Player-confirmed:** the mod author confirmed live boss status application on
  28 November 2026. Remove it from pending playtests. The moving-dash-end proposal
  remains unshipped.
- Onslaught uses the next DASH within three seconds of SPECIAL, for
  30/40/50/60% base bite damage. The author's current summary specifies 15 stagger.
  **Player-confirmed (28 November):** exact rarity scaling and the current DASH
  indicator/recolor. The author then approved Crimson: **#B00924 / #E32636 /
  #650719**. Those values are now packaged in the glow, icon ramp and armed
  fallback. The revised palette has not received a separate in-game check.
- Blood Reserve is restored to vanilla **+20/25/30/35% maximum BLOOD**. The
  movement-speed experiment is removed. Native ownership and tooltip references
  are restored; the retained capacity math and gauge inputs are unchanged.
- Completed Blood Rage applies 40/50/60/70% of each POWER orb or explosion hit
  as BLEED over five seconds. This supersedes the earlier flat 20/25/30/35 idea
  and the old local assessment that missing assets blocked implementation.
  **Player-confirmed (28 November):** the author reports the quest progression,
  completion and BLEED behavior are correct. Remove these from pending checks.
- Puncture bursts on deaths under Carmilla-applied BLEED for 2/2.5/3/3.5× base
  damage, with the restored fire visual and no Ignite.
- Razor Claws is vanilla again; the additional 15% ATTACK speed was reverted.

The original local builder, tests and binary snapshots remain historical.
The current archive revision is reproducible with
[`revise_0411.py`](../../tools/carmilla_rework/revise_0411.py), which accepts the
hash-pinned original 0.4.11 ZIP. See [revision notes](releases/0.4.11.md). Do not rebuild or call the local
0.4.3 candidate current merely because those files remain here. The previous
instruction to keep 0.4.3 belongs to that historical iteration.

## Current base-game builds — author’s baseline, 28 November 2026

Read [build-baseline.md](build-baseline.md) and [build-baseline.json](build-baseline.json)
before selecting another rework. The author supplied three screenshots and the
relative power ratings **DEFENSE + ULTIMATE 10 / SPECIAL 8 / POWER 4**. These are
qualitative assessments of power, safety and ease, not measured DPS ratios,
individual talent tiers or results for the reworked 0.4.11 package.

All icons were visually matched against official Carmilla artwork. Each strip
shows nine talents and one ULTIMATE, preserved left to right:

1. **DEFENSE + ULTIMATE — 10/10:** Bat Master, Dispersion, Aggressive Flock,
   Sadism, **Blood Lash**, Cruel Strike, Razor Claws, Angel and Demon,
   Victimization, Mass Punishment. The author’s strongest current meta route:
   extremely safe, powerful and easy to clear with.
2. **SPECIAL — 8/10:** Life Essence, Go for the Throat, Dispersion, Sadism,
   **Impalement**, Injection, Victimization, Flesh Rip, Angel and Demon,
   Torture of the Pale. The author says players usually choose **Bat Master**
   instead of the pictured Life Essence for traversal, scouting and stealing.
3. **POWER — 4/10:** Blood Rage, Furious Tempest, Dispersion, Flesh Rip,
   **Impalement**, Sadism, Injection, Wild Heart, Victimization,
   Torture of the Pale. The weakest of the three. The author rates vanilla
   Blood Rage poorly and says **Bat Master** is usually preferred. The video
   predates the Impalement nerf according to the author; **Blood Lash + Cruel
   Strike + Mass Punishment** is the better current finish and can trivialize
   the last third of a run. No exact video date/patch or source URL was supplied.

Do not silently replace the pictured talents with a fabricated modern ten-slot
loadout. Show the original selection and today’s stated adjustments separately.
“Speed” from Bat Master describes map traversal and sustained out-of-combat
DEFENSE, not a separately asserted movement-speed stat modifier. Its opportunity
cost includes scouting and stealing even in builds centered on another ability.

**Shared picks:** Dispersion, Sadism and Victimization occur in all three examples.
**Absent:** all seven red Carmilla rework targets. Absence from these examples is
not proof that a talent is universally nonviable. Preserve saved S/A/B/C/D ranks.

The previous general concern about levels 6–9 must be read by build: the leading
DEFENSE + ULTIMATE route is described as safe throughout. Evaluate whether a
proposal improves POWER/alternative starters or mostly strengthens the leading
path. Earlier recommendations remain proposals to reassess, not selected work.
Vanilla Blood Rage’s weak balance assessment does **not** reopen the confirmed
mod BLEED reward or establish a 4/10 rating for the modded POWER build.

Original screenshots, cropped strips and official icon metadata are stored in
`evidence/build-baseline/`. The site’s `#builds` page shows all three paths.
This request changes context/site content only; no further gameplay rework.

## Current design philosophy and community context

The author's assessment: Bat Master and Blood Orb make the early game strong;
levels 6–9 are weaker; Mass Punishment + Cruel Strike creates a strong level-10+
spike. A volatile talent pool leaves too many underwhelming alternatives.

The four goals are to reduce outliers while preserving standalone talent value,
smooth the curve without that combo, keep uninvested POWER useful late, and
respect deliberate limitations. Preserve BLEED, BLOOD/health as resources,
mobility and the Dhampir identity. Reduced night healing, no base armor/shield,
and meaningful resource costs are constraints, not automatic defects to remove.

[rework-context.json](rework-context.json) contains the complete organized material:

- Five themes and sixteen ideas: POWER/TRAIT, BLOOD economy, TRAIT uptime,
  BLEED/sustain, and finishers/movement.
- Attributed reports from Heredos and Pam about Cruel Strike × Mass Punishment.
  Multiplication, finisher access, 360° coverage and dash mobility are distinct
  hypotheses. Reported damage numbers are not a validated formula; 35 × 4.2 is
  147, not the quoted 183. No nerf has been selected.
- Blood Reserve capacity/generation and stored-blood damage ideas are competing
  deferred alternatives to vanilla capacity; the movement bonus was reverted. Boiling Blood's two refresh rules
  are also alternatives. “Vajra treatment” for Puncture remains undefined.
- Life Tap during POWER already has a release implementation path; it is not a
  fresh unimplemented idea. Blood Rage's proposed TRAIT explosion is separate
  from its shipped BLEED reward.

The original conversation dates and a public chat link were not provided. Quotes
are attributed only where the user supplied a name. Idea-to-goal mappings are
editorial organization, not new decisions or measured results.

## Workbench organization

- `#builds`: three pictured builds, 10 / 8 / 4 ratings, current starter/finish
  preferences and source screenshots. Base-game assessment, separate from the mod.
- `#direction`: goals, qualitative power curve, identity and constraints.
- `#review`: current 0.4.11 behaviors and verification status; 0.4.2 inspection
  retained in a collapsed historical section.
- `#feedback`: new community discussion and all ideas; earlier discussion archived.
- The Onslaught color-study page has been removed after approval. The applied
  values and rendering references remain in [onslaught-visual.md](onslaught-visual.md).
- Talent comparison remains the landing page. Base kits, talent buckets and
  browser-saved tiers retain their game-reference purpose and user overrides:
  Heartbreak / Mistress of Pain / Mass Punishment are ULT-only, Cruel Strike is
  DSH-only, Injection is SPL-only.

Keep removed pages removed. The resolved Life Tap / Angel and Demon / Gust
interaction remains closed, and version-matching work remains deferred.

Next candidates are recorded in [recommendations.md](recommendations.md): Boiling
Blood and Seductive first, then Heartbreak and Mistress of Pain. These are
proposals only; Blood Reserve remains vanilla.

Current package SHA-256: `386d67fc8df436c3446f1a12bb5f4ead72c77308e6d1645c2f8c461f5caf7b1e`.
The version remains 0.4.11. Blood Rage, Life Tap, Puncture, Onslaught damage and
Impalement gameplay are preserved. New color and Reserve restoration passed
package checks; no separate live playtest of this revision is claimed.

---

# Historical session record — 26 November 2026

Everything below preserves earlier reasoning and local candidates. It is not the
current release contract; the 0.4.11 section above takes precedence.


## Purpose and boundary

The user requested a talent/synergy hardening pass, a review of their edited package, and a local HTML workbench. Scarlet and Aladdin are comparison cases for broad build connectivity. The initial study was read-only. The subsequent request authorized engineering fixes and packaging, with Onslaught limited to damage rather than copied bite effects.

Reviewed input: `/Users/javan/Downloads/carmilla-rework/`, manifest version **0.4.2** by Arch. See `package-hashes.json` for exact hashes. The screenshot repeats the earlier inventory and is not independent evidence of game mechanics.

Historical local output: **0.4.3 test candidate**, `/Users/javan/Downloads/carmilla-rework-0.4.3.zip`, on `codex/carmilla-rework-fixes`. See [release notes](releases/0.4.3.md) for fixes, reproducible build instructions, validation and remaining work. The original input and game/save files were not changed. The study branch remains the historical comparison snapshot.

## Prior user choices versus this package

- Seductive Provocation: requested activation at the end of a completed dash, retaining its existing cooldown. This is still pending; the package keeps a directionless-DASH taunt controller with a six-second value.
- Blood Reserve: replace capacity with 10/15/20/25% attack speed above 50% blood. The supplied graph contains this threshold and modifier; gameplay behavior is untested.
- Onslaught: SPECIAL arms DASH; damage only, with no copied bite talent effects. The user approved **30/40/50/60%** of base SPECIAL bite damage. The 0.4.3 candidate applies those fractions, disables the five private copied effect entries, removes bite callbacks, fixes dash priority/readiness, and retains the three-second timer. The original 0.4.2 values were 100/125/150/175%. Generic SPECIAL-category listeners still need gameplay testing.
- Blood Reserve's 0.4.3 revision adds explicit speed-state cleanup on talent-state exit without changing the supplied threshold or rarity values.

## Working assessment

Carmilla has meaningful bridges already: blood generation/spending, bleed into critical payoffs, SPECIAL into POWER through Injection, target-side damage through Victimization, and attack/ultimate links. Her problem may be reliability and reach rather than a shortage of links. Some bonuses ask for a particular casting history or a status that expires while the player channels. A capacity bonus can have real value without offering enough value per talent slot.

Scarlet's shared combo-point economy connects multiple generators and spenders to repeated general rewards. Aladdin connects movement, blade retrieval and enchantment to multiple follow-ups. Those are useful patterns, not guarantees of universal synergy: both received targeted talent replacements in 1.06, and both retain prerequisites and opportunity costs.

## Veteran feedback — verbatim, reported observations

> so like for example blood rage (starting talent) doesnt synergize with injection... for some reason.. clear design flaw if you asked me

**Working interpretation:** Plausible completion-bonus gap; not zero shared value. Blood Rage’s quest rewards general DMG, which can still help other attacks. Its completion condition checks POWER blood use and the hold chronometer. Injection uses the Power Orb spawner with an “explode now” value, so a held-cast reward is not automatically inherited. The final orb formula is missing.

**Check:** Compare Injection damage before/after quest completion at identical DMG, rarity, level and target; separately test a qualifying held POWER cast. Control for DMG earned during the quest.

> blood reserve is completely artificial, only impalement ultimate TRULY benefits from it.

**Working interpretation:** Strong concern about payoff, too absolute as a mechanics claim. Impalement directly converts blood spent into damage. Capacity also buys potential channel/winged uptime and reduces overflow, but only when blood generation can fill it. That makes the value less visible and less immediate. The submitted replacement turns reserve into an ATTACK payoff and introduces a new spend-versus-hold tension.

**Check:** Compare time at full blood, wasted generation, channel duration, and Impalement damage. Separate “has a benefit” from “worth a talent slot.”

> bleed ticks only for 5 seconds I believe, +-, so flesh rip and furious tempest have almost zero synergy.. by the time you stack your tempest, bleed fades out so your flesh rip is offline and you rely on your teammates applying bleed

**Working interpretation:** Timing friction supported; exact duration unverified. The package’s Tempest ramp duration is 3 seconds. If bleed lasts 5 seconds and POWER begins immediately, a 2-second full-ramp overlap is possible before animation and travel costs. That is fragile rather than inherently zero. Bleed duration, refresh rules and channel-end sampling need the missing status/orb data or a controlled run.

**Check:** Apply your own bleed, start POWER after a measured delay, and release before/after expiry. Repeat using Dispersion and teammate bleed. Log crit rate and damage separately.

## Inventory rules

- 26 selectable talents: 4 starting, 18 standard, 4 ultimate. Official buildmaker tier values 0/1/3 establish these buckets; tier 2 records are the two ultimate abilities, not additional talents.
- Internal grouping is independent of acquisition tier and functional scope. Injection is in `Skill Power Special Bomb` but starts with a SPECIAL bite. Onslaught remains internally `Attack Special Rush` despite the mod's DASH input and SPECIAL category.
- Starters normally exclude one another. Do not suggest Life Tap + Blood Rage, Life Essence, or Bat Master as a normal selectable combination.
- Base and Update6 must be read together. Preserve both layer identities; this package does not prove there are no other active layers in the user's install.
- Blood Shards / `Power Projectile`, Tearing Slide / `Special Cross Damage`, and old `Passive Taunt` paths are present in the binary/text but absent from the official selectable list. They are not counted as live talents.
- Component references can sit in owned subobjects. A top-level decoder displaying `(none)` is not sufficient proof that a tester or collector is empty. Blood Reserve's threshold and the copied bite effects were inspected in those subobjects.
- Numeric union order, rounded card values and final damage are not interchangeable. In particular, the official buildmaker displays Dispersion differently from a wiki listing; do not promote a raw scalar to final damage.

## What was checked

The following describes the original 0.4.2 study. The 0.4.3 candidate additionally passed 57 automated tests and package lint with zero errors/warnings; see the release notes. Neither set of checks proves in-game behavior.

Both supplied entities parse and round-trip byte-for-byte (1,091 base components; 40 Update6 components). All 13 language banks were parsed; replacement rows 18 and 40 are English in every language. Basic Attack Speed's data-defined key was independently matched using the repo's key function. The Blood Reserve float test uses a strict greater-than comparison against 0.5. Dash-selector references and copied damage references were checked by GUID, not just their readable labels.

A full link check with only this package cannot resolve inherited game assets: Base returned 453 errors and one warning; Update6 returned 17 errors. These are not claimed to be 470 mod defects. Layout/round-trip validation is not an in-game pass.

## Evidence still needed

Matching pristine entities and exact game version/platform; Hero_Common/Character_Common and hero definitions; Carmilla's Power Orb, bat projectile and ultimate child entities; bleed and seed status data; actual timing, modifier lifetime, host/peer and gameplay tests. No pristine baseline exists here to prove all changes or confirm unchanged talents. Full entity replacements can carry unintended old data forward across patches or conflict with another mod.

## Sources

- Supplied package and repository readers: `entity_graph`, `entity_fields`, `entity_graph_edit`, `entity_check`, `talent_writer`, `item_effect`, `item_modifier`, `text_patches`.
- Official buildmaker: https://buildmaker.ravenswatch.com/ — its observed `/api/game-heroes/carmilla?lang=en`, `/scarlet?lang=en`, and `/aladdin?lang=en` endpoints were retrieved read-only on 26 November 2026. Card intent, tiers and selected comparison examples; not runtime proof.
- Official 1.06 notes: https://store.steampowered.com/news/app/2071280/view/713409051455653305 (12 October 2026); readable announcement mirror https://steamcommunity.com/app/2071280/allnews/?l=english .
- Repo name map: `apps/docs/src/content/docs/reference/talent-names.md`.

See `research.json` for the complete editable inventory and `review.md` for specific findings. All synergy descriptions are classified analysis unless a particular effect/link is explicitly confirmed.

## Comparison and rework-focus additions

The user requested a new Scarlet/Aladdin talent map and a shared base-kit map for all three heroes. These are now separate pages in the same workbench. Both retain the original package review and Carmilla inventory.

- 52 Scarlet/Aladdin talents, 26 each (4 starting, 18 standard, 4 ultimate), matched to the official buildmaker snapshots. Whitespace in two published names is trimmed for display.
- Eight base ability slots per hero, with Scarlet’s human/werewolf variants, Carmilla’s normal/Winged Form costs, and Aladdin’s separate wish outcomes.
- Base Scarlet ATTACK creates points; POWER spends them. Additional generators/spenders are talents. Base Aladdin SPECIAL generates enchantment, ATTACK uses it, and POWER/DEFENSE do not inherently spend it. Carmilla’s blood funds channels and Winged upkeep; Impalement still consumes all blood in Winged Form under 1.06.
- Passive/triggered behavior is separate from resource role. Adrenaline rewards an existing spend; it does not charge again. Enchanted Jinn adds spending to POWER. Some transformed Aladdin attacks have unspecified per-hit enchantment accounting, which remains marked as unverified.
- These pages use published descriptions and community base-ability references; they are not engine tracing or gameplay verification. The current official list takes precedence over older repo/wiki talent names.

User-selected first rework targets: **Heartbreak, Mistress of Pain, Boiling Blood, Blood Reserve, Onslaught, Seductive Provocation, Puncture, Dream Scimitars, Sand Vortex, Spinning Strikes.** “Dream Scimitar” was normalized to the official plural name. Names are red and carry a Rework focus label. This is prioritization only; no new changes to these talents were decided.

Additional base references: https://ravenswatch.wiki.gg/wiki/Scarlet and https://ravenswatch.wiki.gg/wiki/Aladdin . The Carmilla base map also uses supplied text and Update6 evidence checked against the official 1.06 notes. Raw official talent snapshots are in `.artifacts/carmilla-review/official-{Scarlet,Aladdin}-atlas.json`.

## Simplified all-hero talent comparison

The user clarified that the main comparison should be one simple table, with all three heroes as columns and ability sections as rows. The prior Scarlet/Aladdin filter-heavy view was replaced at `#talent-map`, and this comparison is now the landing page. Carmilla's detailed package inventory remains available separately.

All 78 talents are represented. Direct triggers, effects, and explicit scaling connections can put the same talent in multiple sections: Cruel Strike appears under DASH/ATTACK/DEFENSE; Leaping Strike under DASH/ATTACK; Injection under POWER/SPECIAL. Broad shared-resource or stat effects remain in General & resources rather than being expanded to every indirect beneficiary. Short annotations distinguish attack-speed bonuses, attack damage scaling, and wish-only effects.

The table uses the published game reference. In particular, Onslaught appears under SPECIAL and ATTACK; its modified 0.4.2 DASH path remains in the package review. All ten user-selected rework names retain red styling. `talent-groups.json` holds the explicit grouping map; original detailed datasets are retained.

## Current session direction

The user confirmed the Life Tap / Angel and Demon / Gust interaction is resolved. It is removed from active feedback, defect hypotheses and retest lists; do not bring it back as an open concern. Version-matching work is deferred at the user's request. Focus on talent design and the requested UI.

A new `#carmilla-tiers` page contains all 26 Carmilla talents in an editable matrix with S/A/B/C/D/Unranked rows and ATK/PWR/TRT/DSH/SPL/DEF/ULT/Passive columns. No rankings are preassigned. Rework-focus names retain red text. Drag/drop and click/keyboard placement share browser-local saved rankings, with undo and reset. Ability tags replace acquisition-tier labels. Buckets use the existing game-reference mapping; overlapping talents appear in all relevant columns and share one ranking. The existing three-hero comparison remains separate.
