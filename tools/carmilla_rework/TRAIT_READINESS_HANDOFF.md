> **SUPERSEDED, 30 November 2026:** The author replaced the TRAIT-reset design
> with +20/30/40/50% maximum BLOOD and matching generation. BR-READY-01 is no
> longer required. The material below is historical; do not implement it.

# BR-READY-01 — Blood Reserve must preserve its proc while TRAIT is ready

**UNFINISHED / APPROVED / awaiting native game data.** Recorded 30 November 2026,
America/Toronto. The author asked to leave this clearly flagged for an agent
with game-file access. This is an implementation task, not an unselected idea.

> can you make it so blood reserve's proc is only activated if the trait is not already ready?

> not currently, can you flag that for now in the files, I can hand it off to another agent that does have access to finish it off. you can do everything else but just flag it's unfinished, make sure it's clearly annotated in the files etc

## Current package and intended change

Current resource candidate: **0.4.12**, on `codex/carmilla-0.4.12`, built from
the revised 0.4.11 ZIP. The original readiness handoff changed no gameplay.
A subsequent approved 30 November revision extends Onslaught from 3 to 6 seconds;
keep that change when completing this task. Blood Reserve still has the bug.

- Candidate filename: `carmilla-rework-0.4.12.zip`
- Candidate SHA-256: `2fd9fc77193c9e393a3b68e576739952a13690d871327cbcb60599184f6d511e`
- Source SHA-256: `386d67fc8df436c3446f1a12bb5f4ead72c77308e6d1645c2f8c461f5caf7b1e`

Currently: talent owned + full BLOOD + normal form + Reserve ICD ready starts
the internal cooldown and sends the TRAIT reset, even if TRAIT was already ready.

Required: **only do both when the transformation TRAIT is actually on cooldown.**
While TRAIT is ready, preserve Reserve's availability and do not send a reset.
Keep 20/17/14/11 seconds, normal-form/full-BLOOD restrictions, capacity replacement,
Puncture, MP, the six-second Onslaught window, and all other gameplay unchanged. Keep version 0.4.12.

## Exact edit points

- [resource_rework.py](resource_rework.py), `patch_reserve()`, marker `BR-READY-01`:
  add the grounded native condition to `tests` in `Blood Reserve Full Normal Form
  Tester`. Its `on_true` starts `State Blood Reserve Refresh Cooldown`, which starts
  both the timer and `Blood Reserve Clear Trait Cooldown`. Gate that entry point;
  gating only the sender would still waste the internal cooldown.
- [revise_0412.py](revise_0412.py), report field
  `blood_reserve_already_ready_trait_consumes_proc`: remains **true** deliberately.
  Change it only once the gate is actually wired and tested offline. A status flag
  does not implement the behavior. Update the tooltip/notes as needed.
- [tests](../../tests/test_carmilla_0412_revision.py): extend the serialized
  Reserve predicate test, lifecycle/reset test and exact object allowlists.
  Their current three-condition truth table describes the existing implementation.

## Missing evidence and useful leads

Local files contain a reset path but no verified native TRAIT readiness or
remaining-cooldown accessor. The package's hero/orb/UI value references were
searched, as were the SDK and current fork/main. No new getter was established.
There is no extracted corpus, game executable or usable Ghidra project here.

- `Trait Ability Controller` is the transformation controller in Carmilla's
  base entity. Do not confuse it with `Trait Life Tap Controller`.
- Update6 Life Tap disables the slot cooldown (`value_11 = false`, `value_4 = 0`)
  and uses its own ten-second timer. Preserve that timer and the instant input path.
- `R.ability.ready()` means the SDK has discovered a target for event dispatch;
  it **does not** report whether TRAIT is ready. Do not use it for this gate.
- `CLEAR_TRAIT_CD` with a true payload on self is the existing reset sender.
  That proves reset support, not a way to read cooldown state.
- The partial Carmilla life-bar file has `Dt Ability Controller Dash Listener`
  (`oCDtEntityCpntAbilityCtrlListenerSettings`). The Onslaught highlight reads
  boolean key `0x1ae7ff2e` from it. **Its exact meaning is not established here**;
  it must not be reused as a TRAIT-ready key on that evidence alone.
- Inspect native `Hero_Common`, `Life_Bar_Hero_Common` and their inherited UI
  getters, or the executable's ability-controller value dispatch. Record the
  actual component, accessor, type, target binding and observed semantics.
- Do not infer readiness from input eligibility, stun/channel locks, elapsed
  time since last use, a hardcoded 15-second timer, or merely exiting Winged Form.
  Those can disagree with real cooldown reductions, resets and charge availability.
- If an extra transformation charge can be available while another is recharging,
  TRAIT is already ready: it should not consume Reserve's proc. Verify the native
  signal accounts for this, if applicable to the controller.

## Read-only collection on the game machine

The exporter now supports `--ability-ui`, adding the native common, hero-common
and Carmilla life bars plus their parents to the usual Carmilla/common entities.
It preserves original bytes and hashes and explicitly reports missing files.
It does not read saves, apply a mod, alter a game file or overwrite an export.

From this branch's checkout, with paths adjusted for that machine:

```powershell
py tools/carmilla_rework/export_data.py --game-dir "C:\Games\Ravenswatch" --ability-ui --output "$env:USERPROFILE\Desktop\carmilla-trait-readiness.zip"
```

For an extracted mirror:

```sh
python3 tools/carmilla_rework/export_data.py --corpus /path/to/uncooked --ability-ui --output /path/outside/corpus/carmilla-trait-readiness.zip
```

An export is evidence to inspect, not proof of a usable getter. If those native
graphs do not name a sufficient signal, inspect the executable's value dispatch.
Use documented SDK/data mechanisms; new runtime capability belongs in the SDK,
with pointer validation, symbols, required tests and owner review. Do not ship
raw addresses or memory access in mod Lua.

## Acceptance cases

| Preconditions (talent owned unless stated) | Expected |
| --- | --- |
| Full BLOOD, normal form, Reserve ready, TRAIT ready | No reset event; no Reserve cooldown starts. |
| Same, but TRAIT has remaining cooldown and no ready transformation charge | Exactly one reset; Reserve cooldown starts at its rarity duration. |
| TRAIT ready, stay full longer than Reserve's duration | Reserve stays available; no periodic wasted procs. |
| TRAIT becomes ready naturally or from another reset before eligibility | No Reserve proc. |
| Below-full BLOOD / Winged Form / Reserve cooling down / talent absent | No proc, even with TRAIT on cooldown. |
| Reserve cooldown ends while full but TRAIT ready | Preserve the proc until a useful reset becomes possible. |
| Life Tap timer running | Transformation reset must not clear or restart Life Tap's timer. |

Test all rarities, form transitions, external cooldown reductions/resets,
same-frame expiry/reset ordering and any extra-charge case supported by the kit.
Inspect actual serialized predicates in regression tests; do not only test a
separate simulation that could pass while the package still lacks the gate.

Run the focused package checks with `CARMILLA_0411_ZIP` set to the pinned source,
rebuild to a new non-overwriting filename, and confirm the changed-object/member
scope. Then test in game. Preserve the old candidate and its checks for comparison.

## Documentation to finish after implementation

Update this status, the builder report, candidate README/release notes/checks and
the standalone `JWZY/carmilla` site's context, release status and rubric wording.
The site records this as **approved but unfinished**. Keep its published 0.4.11
baseline and prior rubric snapshots intact. Do not remove the current limitation,
raise a grade or claim a playtest merely because this handoff exists.
