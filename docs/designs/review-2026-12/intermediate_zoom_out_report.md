# Stage 8: Intermediate Zoom Out

Target: `docs/designs/chimera-wing-godot-foundations.md` (full file), read with the Stage 5, 6 and 7 reports.
The document was not edited between stages. This stage judges the recommended fixes: apply now, defer to a
later document, or decline.

**Verdict: revise, cutting before adding.** Applying every recommendation would turn the design into a
collision and replay specification. Apply the cuts (Z1, Z4, Z7) first; most of the Stage 7 additions then
fall away or move to later documents.

One check made: Stage 7's blocker holds. The Last Shogunate's `play_journal.gd` stamps wall-clock time, drops
queued lines and never gathers in a windowless or test run.

## Conflicts between reports, and which side wins

| # | Severity | Conflict | Verdict |
|---|---|---|---|
| 1 | Major | Z1 (reduce steps 5 to 7 to rules) against D-M2 (specify wrap, swept tests, layers, field sizes) | **Z1 wins.** D-M2's content belongs in the side, ring and behind-the-ship documents. Apply now only the honest wording: line 299, "the same rule serves all four", becomes an expectation to be proven per mode. Holds only if the two new adapters leave step 3 (item 3). |
| 2 | Major | Z4 (drop silencing and specials) against D-N3 (say what happens when the current form is silenced) | **Z4 wins.** Remove the state, HUD marks, events and `ShipState` fields; keep a two-sentence definition inside the open question. D-M7 then shrinks to "every event the stage can cause". |
| 3 | Major | Z2 (defer the two new adapters) against C1 (owner first-look in four views in step 4) | **Decline C1; apply Z2's deferral. Needs the owner's decision,** because the goal at lines 124-126 and Alternative T are his. C1 overloads step 4 further. Arithmetic-only adapters do not deliver the goal, so they are speculative code. Deferring costs a re-record, which is one command once the bot makes recordings. |
| 4 | Major | D-B1 against copying the journal mechanism | **Apply now,** as one paragraph and a corrected diagram: the replay check is taken over the simulation's in-memory event list; the file writer and the views subscribe to it; bot runs do not write into the owner's journals. |
| 5 | Major | C3 and D-M4 (text comparison, checkpoints, fingerprints, whole numbers) | **Split.** Apply: compare event text and report the first differing line; state that gating recordings are made by the policy bot on fixed seeds. Decline: per-part checkpoints, data fingerprints, and whole-number positions (the promise is already limited to one machine type, and the game is Windows only). |
| 6 | Major | C4 against D-M6 | **Apply D-M6's minimum:** copy `ShipState` at handover, derive each part's seed from the mission seed and part number, put the ship state in `part_start`, one carried-fields list. **Decline** "the runner supports all three restart rules": building three to avoid asking the owner one question is speculative. |
| 7 | Major | D-M8 (grid or band first pass) | **Decline the first pass; apply a measurement.** Measure the tick at the bullet and target caps with an artificial load in step 3; add a first pass only if the 2 ms budget fails. Move the 20-seed bot runs out of the fast command. |
| 8 | Nit | S-M1 and D-M9 (Risks table) | **Apply a short section** of about five rows from the scattered risks, plus "security: none, offline, no network". Decline the failure-case list, except one line on which bullet is refused at the cap. |
| 9 | Major | D-M1 (split the adapter) | **Apply now.** Stick mapping, axes in use, wrap and legal moves are play rules sitting in `scripts/view/`, where the purity test does not look. A file move, cheap now and costly after step 3. |
| 10 | Major | D-M5 | **Split.** Apply one line each: pause sits outside the simulation and the recording; events also go to the view and sound. Decline view-side smoothing (it contradicts a hard number), stable ids and the bullet drawing method. |
| 11 | Major | Z5 against C2 | **Apply Z5's keep-or-drop check on placeholders for the two new views. Needs the owner's decision,** because it relaxes the goal at 114-116. Decline C2's camera-preset rule as design text. |
| 12 | Nit | Z7 against Stage 6 finding 4 | **Z7 wins.** Move the repeatable mission to Phase 2 rules. |
| 13 | Nit | S-M2, Y-M4, Y-M8, S-N4, S-N6 | **Mostly decline.** Apply only the Y-N2 rewording and a pointer for Alternative K. Rewriting 20 alternatives adds length without changing a decision. |
| 14 | Nit | First tenet, glossary, step references | **Apply now.** About 15 lines, each blocking a fresh reader. |

## Missed by all three stages

**A. Major. Step 3's exit check cannot pass with step 3's files** (lines 722-723). Apply now.
- It needs "a stage with one enemy type", but there is no stage, enemy, path or pattern data, and no
  `ship.gd` or `bullets.gd`, until step 4.
- It needs a run "with the view attached", but `stage_view.gd` and `stage.tscn` are created in step 4.
- `sim.gd` holds a ship that does not yet exist.
- Fix: move a minimal ship, one bullet kind, one fixture stage and a bare stage view into step 3.

**B. Major. The owner sees nothing until the end of step 4, roughly 110 files in.** Apply with A.
- The Problem section names late feedback as a root cause.
- The fix for A gives a ship flying on screen at the end of step 3, as an unlabelled build, not a sign-off.

**C. Nit. The coverage rule at line 919 is already broken by the plan.** `sim.gd` and `events.gd` have no
unit test file in any step.

**D. Nit. Checklist item 7 is "on the owner's PC", but `test_budget.gd` runs wherever the suite runs.** Say
which machine gates the sign-off.

## Order of work

1. Cut: Z1, Z4, Z7.
2. Restructure: Z6, A, D-M1.
3. Add: D-B1, and items 5, 6, 7 and 14.
4. Put to the owner: items 3 and 11.
