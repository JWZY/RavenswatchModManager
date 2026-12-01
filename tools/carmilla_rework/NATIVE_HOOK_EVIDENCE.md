# Native hook evidence — 30 November 2026

> Scope update, 1 December: keep regeneration replenishment only. The paid-Life-Tap
> trigger is removed and the BLEED secondary effect is deferred. The research
> below is retained for provenance; it is not authorization to resume BLEED work.

Read-only investigation of the author-supplied Ravenswatch-mb folder. No game,
loader, cooked assets or saves in that folder were modified. The research
exports/disassembly are local scratch files under /tmp/carmilla-native, not
required at build time. No executable addresses are used by the mod.

## Provenance

| Reference | SHA-256 |
| --- | --- |
| Ravenswatch.exe | `e04db5c457dd301016e2f22d18bd780b368ae9e3a34653fa363457b42dd17a68` |
| Character_Common.entity.ot.EntitySettingsResource.gen | `81d478a9dda16c129562782d4973792a7efbd026df05fa7f171d1d0c498407b3` |
| Hero_Carmilla.entity.ot.EntitySettingsResource.gen | `6bb14e4af08dcce2be141081058654d90929d2bd23142483d575535e689f4b3d` |
| Hero_Kintaro.entity.ot.EntitySettingsResource.gen | `f508dfcd815687f9c344768fdd8c2f3519c3f4cf52dc78a97e84444d589015ff` |

The corpus is partial: 7,977 cooked files, with 27 of 77 relevant entity-map
entries available. Native Carmilla is a reference, not a replacement for the
pinned mod entity. The builder still starts from the exact revised 0.4.11 ZIP.

## Life Tap: the missing half of parallel input handling

Kintaro's Dismounted Basic Attack Bear Control Tester reads mapped TRAIT
`0x15e13a43` and performs a command beside the current action. His Dismounted
Basic Attack Interruptible Condition is an OR of DASH, POWER, SPECIAL, DEFENSE
and ULTIMATE input; TRAIT is deliberately absent. His defensive predicate also
proves ATTACK input `0x15e13a3b`.

The old Carmilla candidate already had the parallel mapped-input payment route,
but Primary Abillity Is Interruptible Condition still returned the POWER-loop
state unconditionally. The new condition is:

`POWER loop AND (not Life Tap mode OR TRAIT released OR another action input)`

Other action input means ATTACK / SPECIAL / DEFENSE / DASH / ULTIMATE. Held
POWER is excluded. The guard depends on Life Tap mode, not cooldown/payment
eligibility, so a rejected Life Tap press alone also cannot cancel the loop.
Normal transformation, channel state/orb/charge, input edge latch, cost, separate
10-second timer, ability lock and paid event are unchanged. This is a grounded
repair hypothesis awaiting live validation, not proof of the root cause.
Other active abilities are outside this repair's scope.

We did not guess controller value_10 or change Life Tap self-damage value_40.
Executable tracing maps the latter through damage-def byte +0xb9 to the
'damage interrupt interaction' branch; changing it to match another health
payment would not establish channel preservation. Mad Hat's hero-common graph
uses an independent damage event, but is not itself a drop-in input controller.

## Boiling Blood: regeneration presence and replenishment

Character_Common owns `State Has Regeneration Modifier`, raw GUID bytes
`045e73fa58ca0f4cb59c2cdb9485f4ea`, path
`[State] Character_Common\Buff Regeneration\State Has Regeneration Modifier`.
Its Regeneration Modifier Listener observes the native modifier holder and stat
`0x16ede058`; it drives that state for regeneration from any source. This closes
the missing-status-reader investigation without a guessed accessor or timer.

The native consumption tester checks owned Boiling + at least one second of
health consumption. Its proc previously disabled the tester for the rest of
that consumption episode. We remove that shutdown and add two conditions:
REGENERATION absent, and a one-second retry lock absent. The proc applies the
unchanged rarity-scaled native modifier/FX and starts the lock. Thus continued
sacrifice replenishes regeneration after expiry; it does not stack each frame
or overwrite another active source. This is replenishment on expiry, not a
continuous extension of an already-active buff. The initial candidate also
invoked this proc from paid Life Tap; that trigger was removed on 1 December
as out of scope. The current build leaves Life Tap payment events unchanged.

## Deferred research: BB-HIT-02 / 20% BLEED (out of current scope)

The executable does contain stat `Apply bleed on all attack` (`0x174b6ad8`).
Static code at `0x1403bebc0` multiplies it by the processed hit amount and builds
a BLEED (`0x173fcdac`) modifier with a 5.0-second duration. It is a promising
central route that might avoid patching every spawned entity.

It is NOT shipped: its visible 'applied hit' gate is not a demonstrated
'eligible enemy direct ability hit' filter. Native damage callbacks resolve a
character controller through their source collectors; the shared BLEED damage
record itself has a self collector, while Life Tap health damage does not.
Self/status recursion and prop eligibility remain unresolved. Do not infer
exclusions from the label 'all attack'. Trace the final caller/recipient route
or instrument a safe native test before enabling this stat. Per-ability
fallback also needs the missing spawned entities and an actual-hit reader.

If explicitly resumed, the prior acceptance target was: owned talent + any active REGENERATION; 100 qualifying hit damage
adds 20 TOTAL BLEED over 5 seconds; all direct ability/spawned paths; zero
self/status/prop procs; no recursive ticks; normal Blood Rage/Razor Claws
independent; correct credit and co-op authority. An all-source regen timer is
not an acceptable substitute for the native status state.
