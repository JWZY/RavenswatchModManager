# Carmilla kit study — page design

A standalone reading and inspection surface for a working session, separate from the desktop application's UI. The primary task is to distinguish facts, observed edits, and hypotheses before choosing balance changes.

Warm paper (#f6f3eb), dark ink (#282823), muted text (#666358), burgundy (#802f42), and green (#43614c). Newsreader 500 supplies the large headings; locally hosted DM Sans 400/500/600/700 carries body and interface text. Body text is 15px, supporting text at least 12px. Reading columns are constrained; rules separate findings rather than enclosing everything in cards.

Desktop has a fixed section navigation. Mobile uses a scrollable navigation row, stacked discussion columns, and compact talent summaries with complete details still available. Disclosure controls use native details/summary; filters and timeline inputs are native form controls. Focus, skip navigation, live result messages, empty/error states, reduced motion are supported.

Historical inventory data lives in research.json; current release and design context live in rework-context.json. Any future edit should preserve the difference between the official game reference and the modified package snapshot, and keep source evidence next to claims. Do not turn speculative synergies into confirmed interactions through copy changes.

Comparison additions use the same type, paper, and rules. Base kits align by input, then hero; narrow layouts stack heroes within each input. Resource roles use green for generation and ochre for spending. User-selected rework names use accessible red (#b32623), with a text label so color is not the only signal. Comparison data lives separately in base-kits.json and talent-atlas.json.

The main talent comparison is now a plain four-column table: section, Carmilla, Scarlet, Aladdin. It prioritizes visible names over filters and detailed disclosures. Talents repeat in each relevant section. Small notes are reserved for distinctions such as damage scaling or wish variants. On narrow screens, the table scrolls horizontally with the section column fixed in view.

The Carmilla tier page uses S/A/B/C/D/Unranked rows and ATK/PWR/TRT/DSH/SPL/DEF/ULT/Passive columns. Talents keep their game-reference ability buckets when ranked; repeated instances share a single rank. The matrix scrolls horizontally on narrow screens with tier labels fixed in view. Muted warm-to-cool labels distinguish the rows; talent names remain plain text with the existing red priorities. A sticky placement bar provides a click/touch alternative to dragging. Keyboard shortcuts, live announcements, undo, reset and local persistence support an ongoing working session. All 26 talents start unranked; the interface does not prescribe balance judgments.

The rework direction page uses a three-column qualitative curve, four numbered
goals, and paired identity/limitations lists. It never implies measured DPS.
Current release behavior is a three-column table (talent, behavior, evidence),
stacked into labeled entries on phones. Community reports precede theme-based
native disclosures; quotes are optional detail, ideas remain individually
identified, and competing proposals retain their separate status. The previous
package review and earlier feedback remain collapsed historical material. No
new global Sources or session-notes page is introduced.

The Current builds page preserves three supplied icon strips as evidence and
labels their selections in image order. A compact table separates qualitative
build ratings, pictured starters and current preferences. Labeled icons wrap into
two columns on phones; original strips use native disclosure controls. These
ratings never write to individual talent tiers. Base-game strength assessments
are visibly separate from the current mod release and its playtest status.
