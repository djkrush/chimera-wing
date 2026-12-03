# Consolidated Review: Chimera Wing restart in Godot

Target: `docs/designs/chimera-wing-godot-foundations.md` (929 lines). Five stages, eleven reviewer runs, each
in a fresh context. The document was not edited between stages. No reviewer ran code; claims about the two
projects were checked by reading and searching files.

Stage reports: `zoom_out_report.md`, `comprehension_report.md`, `critic_report.md`,
`intermediate_zoom_out_report.md`, `implementation_readiness_report.md`.

## Verdict

**The direction holds; the document is not ready to build from.**

- **What holds.** Every stage found the objective and its reasons clear. A reader with no other files could
  restate both halves. Moving the browser game to `legacy/` keeps it runnable. The split between simulation
  and drawing was not challenged by any reviewer.
- **What does not.** One design fault blocks the replay check. The first, third and fourth build steps cannot
  pass their own exit checks in the order written. Steps 3 and 4 name files without saying what goes in them.
  About half of what is marked "Copy" from The Last Shogunate is tied to that game far more than the plan
  says.

Stage 8's advice governs how to respond: **cut before adding.** Three cuts remove about a third of the
findings; most of the detailed additions other stages asked for belong in later documents.

## Action items

### 🔴 Blockers

| # | Action | Detail |
|---|---|---|
| A1 | **Separate the replay check from the play journal.** | The journal mechanism being copied turns itself off in windowless and test runs, stamps the wall clock, and drops lines when busy. The simulation must emit its own ordered event list with tick numbers only; the replay check compares that list as text and reports the first line that differs. The journal file and the views read from the same list. Bot runs do not write into the owner's journals. The "flag this" key goes into the input record or stays out of the checked list. |
| A2 | **Make steps 1 and 3 able to pass their own exit checks.** | Step 1 registers three autoloads, opens a list and resets systems that are created in steps 3 and 4; give it stub scripts and a blank boot screen. Step 3 needs a ship, one bullet kind, one enemy, one small stage, a bare stage view and one recording; move those in. This also gives the owner a ship flying on screen at the end of step 3. |
| A3 | **Fix the copied test tools so step 1 passes.** | The copied health test demands more than 20 test files and a folder this project lacks. The copied fast-test command reads the other game's world file and carries its area machinery. List what is removed. |
| A4 | **Give the formats and numbers steps 3 and 4 are built from.** | One worked example for each data file (stage, mission, path, pattern, enemy, boss, gun, form roles, hull, registry, recording). The play space's units and bounds for the views in scope. The named random algorithm with a test seed. Whether positions are whole numbers or decimals. Starting play values, or who sets them and when. |
| A5 | **Say what the Blender scripts render.** | No model file is listed and no step makes one. Name the model files, who makes them, the Blender version, sprite sizes and frame counts. |

### 🟡 Majors

**Cuts (do these first)**

| # | Action | Detail |
|---|---|---|
| A6 | **Reduce steps 5 to 7 to rules and exit criteria.** | Their shape is uncertain: the side step waits on the failure rule, and the ring and behind-the-ship views have no reference code and may be left out. A file list written now is a guess a later session will treat as a decision, which is the document's own argument in Alternative S. Each gets a short document when reached. |
| A7 | **Take silencing and special weapons out until each is designed.** | The plan builds a two-value silenced state, HUD marks, journal events and `ShipState` fields while the redesign is open, and carries a special weapon no file defines. Keep a two-sentence definition of silencing in the open question. |
| A8 | **Move the repeatable mission to Phase 2 rules.** | It is a goal with no file, no test and no planet in this document. |

**Restructure**

| # | Action | Detail |
|---|---|---|
| A9 | **Split step 4.** | Move the page builder, art registry, placeholder export and converter into the foundations. Give the ship and the role table their own step with its own exit check. Move the playtest report to when an owner playtest exists. Reconcile the Overview's six items with the build steps. |
| A10 | **Split the "view adapter" in two.** | Stick mapping, axes in use, ring wrap and the bot's legal moves are play rules; they belong beside the simulation, where the purity test looks. Projection to the screen stays with drawing. |
| A11 | **Correct the "Copy" rows.** | `install_build.py` does not export and hard-codes the other game's names; the tool that exports is not in the plan. `build_page.py` has nothing generic to keep and is new work. `play_journal.gd`, `metrics_folder.gd` and `build_stamp.py` are tied to the other game's systems; say what is kept. The text-resources setting belongs in `project.godot`. The export preset needs an include filter for the data files and an exclusion for `legacy/`. |
| A12 | **Name the tag point and tidy the root.** | The checkout is `major-gameplay-improvement`, not `main`. Say which commit gets `js-final` and what happens to each untracked file at the root. |

**Add (short)**

| # | Action | Detail |
|---|---|---|
| A13 | **Handover.** | Copy `ShipState` at each part boundary; derive each part's seed from the mission seed and part number; put the ship state in `part_start`; use one list of what carries across. |
| A14 | **Recordings come from the bot.** | State that the recordings tests depend on are made by the policy bot on fixed seeds, so re-recording is one command. Owner-flown recordings are kept but do not gate. Give the bot its own random stream. |
| A15 | **Numbers for the bot tests and budgets.** | The share of seeds the bot must clear, the time limit, what the "hard setting" is, which machine the 2 ms budget is measured on, and how. Move the 20-seed runs out of the fast command. Measure the tick at the bullet and target caps in step 3 before adding any collision shortcut. |
| A16 | **Checklist item 5.** | "Every event the stage can cause", not every event in the list. |
| A17 | **A short Risks section.** | About five rows gathered from Open Questions and Non-Functional Requirements, plus "security: none; offline, no network" and which bullet is refused at the cap. |
| A18 | **Reader's basics.** | Quote the first tenet. Define silencing, the three forms, the Acen skill and "the brief" at first use. Add a three-line glossary for mode, view and stage. Write step references as "Implementation Plan, Step N". Replace "holds fire" with "keeps the fire button held down". |
| A19 | **Tick, pause and events.** | One line each: where the tick runs, that pause sits outside the simulation and the recording, and that events also go to the view and sound. |
| A20 | **Placeholder export scope.** | List the exact sprites and hull. State that shots, explosions and flames have no placeholder sprite, because the browser game draws them at run time, and that bosses are out of scope. Give the save method. |
| A21 | **Controls and tools.** | A table mapping A, B and Select to fire, special and transform, the form cycle order, default keys; one usage line and output path per tool; how a page choice reaches `docs/decisions.md`. |
| A22 | **Wording that outruns the evidence.** | "Cannot be finished" (nobody has); "the same rule serves all four" (an expectation to prove per mode); "written once" (guns and patterns carry per-view tables: list what is shared and what is per view by design). |

### 🟢 Nits

| # | Action |
|---|---|
| A23 | Title says "first mode"; Alternative T is out of order; "the first ten come from the brief" (it lists thirteen). |
| A24 | Promote Additional Resources and Future Improvements to H2; use one rule for horizontal lines; replace inline "Not taken" bullets with pointers to the Alternatives. |
| A25 | Open Questions: give each a "who decides, needed by" tail; move settled statements out. |
| A26 | Reword "Rejected by author, as an engineering call delegated to Claude" to "Rejected by Claude under the first tenet; the owner can overrule". Add a pointer for Alternative K. |
| A27 | Mark as copy-and-edit the files that have a source in The Last Shogunate: `playtime.py`, the playtest report builder, `test_pack_settings.gd`, `play.cmd`, `test_readme.py`, the Blender effect scripts, `apollo_convert.py`. |
| A28 | Name project settings by key; name the Godot patch version; add the GUT plugin entry and texture import defaults. |
| A29 | Say whether ring-in-atmosphere and behind-the-ship-in-space are deferred; say the step 5 handover has no transition. |
| A30 | Fix the coverage claims at lines 919-920 or add the missing test rows (`sim.gd`, `events.gd`, the owner's tools). |
| A31 | Give PowerShell forms for the Godot commands; say which of the three play shortcuts does what. |

### Declined on Stage 8's advice

| Recommendation | Why declined |
|---|---|
| Whole-number positions for cross-machine repeatability | The promise is already limited to one machine type, and the game is Windows only. |
| Per-part checkpoints and data fingerprints on recordings | Bot-made recordings make re-recording one command. |
| A runner that supports all three restart rules | Building three to avoid asking the owner one question. |
| A grid or band collision first pass | Measure first; add only if the budget fails. |
| View-side smoothing between ticks | Contradicts a hard number. |
| Rewriting all 20 alternatives and removing "hash" and "headless" throughout | Length without a changed decision. |
| A wider field with a leading camera in the side view | Only if the side sign-off reports cramped play. |

## Decisions for the owner

Two findings change goals the owner set, so no reviewer or session can settle them.

1. **The ring and behind-the-ship adapters in step 3.** The owner ruled out throwaway tests. The plan
   replaced them with arithmetic-only adapters written and unit-tested before any stage. Three stages say that
   does not deliver what it promises: arithmetic tests cannot show a view plays well, so the adapters are code
   written on a guess, and the risk of a late misfit remains. The choices:
   - **Defer** both adapters to their own steps and accept that the top-down and side stages may need new
     recordings later (one command once the bot makes them).
   - **First look:** in step 4, fly the one-enemy stage in all four views on placeholder art, labelled as not
     a sign-off, and keep that work as the first draft of each stage. This delays the first sign-off.
   - **Keep** the plan as written.

2. **Real graphics before every sign-off.** The goal is that each mode is shown with approved Planet 1 art.
   For the ring and behind-the-ship views that means making, and possibly paying for, art for modes that may
   then be left out. The suggested relaxation: for those two views only, a keep-or-drop check on placeholder
   art first, and approved art only for a view that survives.

One more is already scheduled in the design and now gates less than it did: **the failure rule for a
four-part mission** (does a failure restart the mission, the planet approach, or the failed part; do shields
refill between parts).

## Traceability

| Action | Raised by |
|---|---|
| A1 | Stage 7 D-B1, D-M4; Stage 5 C3; Stage 9 K-B1; confirmed by Stage 8 item 4 and 5 |
| A2 | Stage 5 Z8; Stage 8 A, B; Stage 9 Y9-B1, Y9-B2, Y9-B3 |
| A3 | Stage 9 K-B2, R-M2 |
| A4 | Stage 9 R-B1, R-B2, R-B3, R-B4, R-M7; Stage 6 finding 5 |
| A5 | Stage 9 R-B5 |
| A6 | Stage 5 Z1; Stage 8 item 1 |
| A7 | Stage 5 Z4; Stage 6 findings 2, 6; Stage 7 D-M7, D-N3; Stage 8 item 2 |
| A8 | Stage 5 Z7; Stage 6 finding 4; Stage 8 item 12 |
| A9 | Stage 5 Z6; Stage 6 finding 3; Stage 7 S-M3, Y-M2 |
| A10 | Stage 7 D-M1; Stage 8 item 9 |
| A11 | Stage 5 Z10; Stage 9 R-M1, K-M1, K-M2, K-M3, K-M4, K-M5, K-M8 |
| A12 | Stage 9 R-M3, K-M7 |
| A13 | Stage 5 C4; Stage 7 D-M6, Y-N3; Stage 6 finding 7; Stage 8 item 6 |
| A14 | Stage 5 C3; Stage 7 D-M3, D-M4; Stage 8 item 5 |
| A15 | Stage 6 finding 5; Stage 7 D-M8, Y-M6; Stage 8 items 7, D; Stage 9 R-M9, Y9-M2 |
| A16 | Stage 5 Z4; Stage 6 finding 6; Stage 7 D-M7 |
| A17 | Stage 7 S-M1, D-M9; Stage 8 item 8 |
| A18 | Stage 6 findings 1, 2, 8-12; Stage 7 Y-M1, Y-M3, Y-M5, Y-M9; Stage 9 Y9-M3, Y9-M6; Stage 8 item 14 |
| A19 | Stage 7 D-M5; Stage 8 item 10 |
| A20 | Stage 9 R-M6, K-M6 |
| A21 | Stage 9 R-M4, R-M5, R-M8, Y9-M7 |
| A22 | Stage 5 Z3; Stage 7 D-M2, Y-M7; Stage 8 item 1 |
| A23-A31 | Stage 5 Z9, Z11, Z12; Stage 6 nits 13-15; Stage 7 S-N1 to S-N6, Y-N1 to Y-N8; Stage 8 C; Stage 9 nits, K-N1 to K-N3, Y9-M1, R-M10 |
| Owner decision 1 | Stage 5 Z2, C1; Stage 7 D-M2; Stage 8 item 3 |
| Owner decision 2 | Stage 5 Z5, C2; Stage 8 item 11 |

## What no reviewer checked

- Nothing was run: no Godot project exists yet, so every statement about speed is an estimate.
- The "46 places" figure for view branching in the browser game was not reproduced (one rough search gave 59).
- The Last Shogunate's `README.md`, its export preset and most of its test files were not read.
