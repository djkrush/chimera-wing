# Stage 7: Critic Review

Target: `docs/designs/chimera-wing-godot-foundations.md`, lines 1 to 658 (everything before the Detailed
Implementation Plan). Reviewers: design, structural and style, each in a fresh context. Standard:
feature-spec-standard.

**Verdict: revise before approval. 1 Blocker, 21 Majors, 17 Nits** (before removing overlaps).

## Design critic

### Blocker

**D-B1. The journal cannot be both the telemetry file and the replay check** (lines 99-100, 312, 317-318,
358-374).
- The journal mechanism being copied loses data on purpose. In The Last Shogunate's `play_journal.gd` it
  stamps wall-clock time, drops the oldest tenth when its queue fills, turns itself off on any failure, and
  never gathers in windowless or test runs.
- The new event list also makes a hash unstable. `start` carries the build stamp, so the hash changes every
  build. `tick_sum` is "every 15 seconds", not every 900 ticks. `flag` comes from a key that is not in the
  input record, so a replay cannot reproduce it.
- Bots writing "the same lines" into a never-overwriting folder means 20 seeds per stage per test run, mixed
  into the owner's playtest report.
- Change: the simulation emits an ordered, tick-stamped event list in memory. The replay check is taken over
  that list, whole numbers only, with no build stamp or clock. The file writer is one subscriber; bot runs go
  to a separate place or nowhere. Put `flag` in the input record or keep it out of the checked stream.

### Major

- **D-M1. The "view adapter" straddles both layers** (271-278, 285-288, 299, 381). Stick mapping, axes in
  use, hit-test axes, ring wrap and the bot's legal moves are play rules that a windowless run needs, yet
  section 3 says a view "can be thrown away without touching play rules". Change: split it into a
  simulation-side play mode and a drawing-side projection.
- **D-M2. "The same rule serves all four" is not supported** (294-299). Ring wrap changes distance, aim and
  homing. In the behind-the-ship view bullets close along the forward axis, so a fixed depth band lets fast
  bullets pass through and needs a swept test. In top-down, a ground gun and the ship differ on the unused up
  axis. Field sizes differ per view. The per-view table of changed numbers is the old branching returning as
  data. Change: specify wrap, swept depth tests, ground and air layers, per-mode field sizes, and a limit on
  what the per-view table may override.
- **D-M3. The wrong-source test does not catch what it claims** (311-312). If play code draws from the looks
  source, runs with and without the view still match. The bot's own randomness is unassigned. Change: hand
  the play source to the simulation directly so it holds no reference to the looks source; extend the static
  scan; give the bot its own stream.
- **D-M4. Hash-only comparison contradicts CUJ 3 and is fragile** (200, 317). A hash cannot "name what
  differs". A hash of JSON text depends on how Godot prints decimals and on `sin`/`cos`. A recording pins no
  fingerprint of the stage data, role table or journal version. "Re-record" is undefined: old input will not
  clear a changed stage, and no line says whether a person or the bot makes recordings. Change: store the
  expected event stream or per-part checkpoints, in whole numbers; add data fingerprints; state that the bot
  generates recordings.
- **D-M5. The tick driver, pause and one-shot effects are unspecified** (249-250, 261-266, 275). No line says
  where the tick runs, what happens on a long frame, or whether pause is inside the simulation and the
  recording. With interpolation off, displays that are not exactly 60 Hz get doubled or skipped ticks. The
  diagram sends events only to the journal, but sound and explosions need them. Views need stable ids and a
  drawing method for hundreds of bullets. Change: specify each; consider view-only smoothing between two
  simulation states.
- **D-M6. Mission handover has no checkpoint** (160-163, 333-334, 349-353). Any restart-at-part answer needs
  a fixed snapshot of `ShipState` plus the random state at part start. How part seeds derive from the mission
  seed is not stated. The carried fields disagree across lines 118, 215 and 333. Change: copy on handover,
  derive part seeds from the mission seed and part number, use one field list.
- **D-M7. Sign-off checklist item 5 cannot be met** (413 against 332, 368, 371). `silenced` and `restored`
  have no cause, `mission_end` pay has no economy, `flag` is outside the simulation; "stated share" and
  "stated time" are never stated. Change: list the required events per stage and give the numbers.
- **D-M8. Performance and test time are asserted, not budgeted** (340, 381, 395, 415, 631). Every bullet
  checks every target with no first-pass sorting; several hundred bullets against tens of targets in GDScript
  is a risk to the 2 ms budget. Twenty seeds per stage in a "fast" command has no time budget. Change: specify
  a grid or band first pass, measure it in step 3, and set bot-suite time limits or move the seeds to the full
  suite.
- **D-M9. No Risks and Mitigations section.** Failure handling is absent for a malformed stage or recording
  file, hitting the bullet cap (which bullet is dropped, and is that repeatable), a homing shot whose target
  has died, and the death of a boss parent with live children.

### Nit

- **D-N1** (338-340). No line says whether the player's ship is a target or how enemy bullets damage it.
- **D-N2** (380-383). A simple bot cannot show a hit was "unavoidable"; reword to "the bot could not avoid it".
- **D-N3** (330-331). The one-usable-form rule does not say what happens when the current form is silenced.

## Structural critic

### Major

- **S-M1. No Risks and Mitigations section.** Risk content is scattered (154-157, 170-172, 319-320, 420,
  631-636). Security appears only as one "Privacy" bullet. Change: add the section after Alternatives
  Considered as a table; move lines 154-157 into it; state security and scale explicitly, even if "none:
  offline single-player, no network".
- **S-M2. Alternatives: attribution and thin reasons** (481-625). All 20 entries open "Rejected by author"
  with no link to a record. Several reasons restate the decision without a trade-off: E (517), G (530), H
  (536), J (549), L (565), M (572), O (587), R (617). K says it "replaced the brief's decision during
  drafting" with no pointer. Change: link each to its entry in the brief or `docs/decisions.md`; rewrite the
  listed reasons as a cost or trade-off (the Cons lines often already hold it).
- **S-M3. "Step N" references collide with the Overview's numbered list** (22-28 against 55, 158, 301, 464,
  611). Change: make the Overview list unnumbered or align it to the seven steps; write each reference as
  "Implementation Plan, Step N".

### Nit

- **S-N1.** `### Additional Resources` and `### Future Improvements` nest under Non-Functional Requirements;
  promote to H2.
- **S-N2.** Alternative T sits between Q and R.
- **S-N3.** Open Questions mixes questions with settled statements and deferrals (167-169, 173-176); give
  every entry a "who decides, needed by" tail and move the non-questions.
- **S-N4.** Inline "Not taken" bullets (239, 279-281, 304-305) repeat Alternatives R, P and Q; replace with
  cross-references.
- **S-N5.** Horizontal rules are used inconsistently.
- **S-N6.** File references are not links; line 645 has an absolute machine path; line 642 names two copies
  of the brief without saying which is the one to trust.

## Style critic

### Major

- **Y-M1. "The first tenet" is never stated** (97, 228, 448, 457-459, 594). Quote it once; give it in one
  sentence at first use.
- **Y-M2. "Step N" is used before steps exist** (55, 158, 301, 464, 611).
- **Y-M3. Core terms are undefined:** "silencing", "Guardian", "Battloid", "the Acen music skill", "the
  brief".
- **Y-M4. Programmer jargon in a plain-English document:** "headless" (281, 317, 485, 592), "adapter" (286),
  "32-bit generator with explicit masking" (309-310), "held actions as bits" (313), "hash" (317),
  "regression" (378). Suggested: "with no window open"; "a fingerprint (hash) of the journal"; "used to check
  that a change has not altered play".
- **Y-M5. "Holds fire" means the opposite of what is intended** (380). Rewrite: "keeps the fire button held
  down".
- **Y-M6. Placeholder quantities** (186, 201, 391, 97, 448, 105). Line 418 already says three rounds; use it
  at 186. Give the share of seeds or say where it is set.
- **Y-M7. Claims that outrun their evidence.** Line 64 "cannot be finished": the evidence is that nobody has
  finished it. Line 281 "It fails when the same stage must replay identically" conflicts with 592-593. Lines
  253 and 540 "already proven": rewrite "already in use there".
- **Y-M8. Rejection reasons that restate the decision** (572, 587, 530, 517, 565).
- **Y-M9. Mixed names for one thing:** "campaign mission" against "story missions" and "story pay";
  "repeatable mission" against "money missions" and "repeatable runs"; "mode", "view" and "stage" used
  interchangeably. Add a three-line glossary after the Overview.

### Nit

- **Y-N1.** Line 536 is garbled ("dropped, the on-foot stages after the cost was laid out").
- **Y-N2.** Lines 594 and 602, "Rejected by author, as an engineering call delegated to Claude", contradict
  themselves. Rewrite: "Rejected by Claude under the first tenet; the owner can overrule."
- **Y-N3.** Three different lists of what carries across parts (118, 215, 333).
- **Y-N4.** Line 101 "pushed only when the tests pass" reads as contradicting 397 and 449 "tests never
  block". Rewrite 397: "a failing test stops a push, never the owner's playtest."
- **Y-N5.** Lines 304-305, "the 46-branch problem multiplied by two more views", is rhetorical.
- **Y-N6.** Line 167 "the natural content of" is not a question; lines 145 and 164 are statements.
- **Y-N7.** Word order at 326-328; "bullets on screen at most" to "peak bullets on screen"; "kills of
  spawned" to "kills out of enemies spawned".
- **Y-N8.** Introduce The Last Shogunate as "the owner's other Godot game" at first mention.
