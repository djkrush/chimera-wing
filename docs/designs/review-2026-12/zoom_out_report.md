# Stage 5: Initial Zoom Out

Target: `docs/designs/chimera-wing-godot-foundations.md` (full file, 929 lines). Reviewers: zoom-out and
inventive-catalyst, each in a fresh context. Neither ran any code; reference claims were checked by listing
and searching files.

**Verdict: revise before approval. No Blockers, 10 Majors, 8 Nits.** The objective and its reasons are clear
from lines 9 to 83, and the root problem is addressed directly.

Confirmed by the reviewers: 28 files in `js/`; the browser game's `CLAUDE.md` is 392 lines; The Last Shogunate
has GUT 9.7.1, the first tenet text and the 4.7 export fault; every file marked "Copy" exists except the two
in Z10. Not confirmed: the "46 places" figure (a rough search gave 59 hits in 11 files).

## Zoom-out reviewer

### Major

**Z1. Steps 5 to 7 are specified file by file against the document's own rule** (lines 53-56, 665, 825-899;
compare 619-625).
- Alternative S rejects one big document because file lists for parts whose shape is not yet known "would be
  guesses that a later session would treat as decisions".
- The ring and behind-the-ship steps fit that description: no reference code, may be left out at sign-off,
  may force a change to the play space. The side step depends on the undecided failure rule.
- Recommend: keep steps 1 to 4 file by file; reduce 5 to 7 to rules and exit criteria, with a short document
  each when reached.

**Z2. Four adapters are built in step 3, but unit tests cannot show the play space fits** (lines 124-126,
301-303, 605-611, 731-732).
- The brief asked for the two new views to be played before the interface is fixed. Tests of projection
  arithmetic prove self-consistency, not that guns, patterns and dodging work.
- Alternative T's stated reason is circular ("there are no throwaway tests").
- Recommend one of: defer `ring_view.gd` and `chase_view.gd` to their own steps and accept the re-record cost;
  or fly a placeholder version of each in step 3 that is kept as the first draft of its stage. If "no
  throwaway tests" is the owner's rule, record it as his decision with his reason.

**Z3. The sharing claimed for "one play space" is thinner than stated** (lines 297-300, 304-305, 779, 838,
861-862, 887-888).
- Guns carry a per-view table, the role table is per view, and enemies, paths and patterns are added per view.
  This is per-view branching moved into data.
- Recommend: one short list of what is shared (ship state, targets and damage, pools, collision, runner,
  journal, bots) and what is per view by design.

**Z4. Silencing and specials are built before they are designed, which makes the checklist unmeetable**
(lines 158-159, 330-332, 368, 413, 785, 794, 818).
- Step 4 builds a two-value silenced state, its HUD marks and tests while the redesign is open; one option in
  the brief is not two-valued.
- No file defines a special weapon, yet `ShipState`, the HUD, the input map and the journal carry one.
- Checklist item 5 requires "every journal event above is written"; `silenced`, `restored` and `special`
  cannot fire in any stage here.
- Recommend: drop the silenced state, the special and their events and HUD parts until each has an approved
  design; change item 5 to "every event the stage can cause".

**Z5. Final art is on the critical path of every sign-off, unpriced** (lines 114-116, 151-153, 170-172,
405-407, 417).
- Each sign-off needs approved Planet 1 art for that view; two modes may then be rejected, and every approval
  is provisional anyway.
- Recommend: record it as the owner's decision; for the ring and behind-the-ship stages add a keep-or-drop
  check on placeholders before art is made or paid for; price the art before step 4.

**Z6. Step 4 holds most of the tooling, and the steps contradict the Overview** (lines 22-28, 53, 665,
767-823).
- The Overview lists six items with approval pages and the placeholder export under foundations and the ship
  as its own item. The plan has seven steps, no ship step, and puts the page builder, three page types, the
  registry, the legacy export, the converter, two Blender scripts, the capture tool, the play-time reader, the
  report page and the skill in step 4.
- The role table must be approved before the top-down stage is built, but its page builder is in the same step.
- Recommend: move the page builder, registry, export and converter to the foundations; give the ship and role
  table their own step; move the playtest report to when an owner playtest exists.

### Nit

- **Z7. A goal with no implementation** (122-123, 352-353). The repeatable mission and "every mode on every
  planet" have no file in any step. Move to Phase 2 rules, with the `planet` and `pay` journal fields.
- **Z8. Step 1's exit check cannot pass as ordered** (681, 695, 745-746). `project.godot` registers three
  autoloads whose scripts are created in step 3.
- **Z9. Reuse missed.** Marked "Create" where a source exists in The Last Shogunate: `tools/audit/playtime.py`
  and its test, `tools/review/build_playtest_report.py`, `test/unit/test_pack_settings.gd`, `play.cmd`,
  `test/tools/test_readme.py`, the Blender effect scripts, and `tools/art/apollo_convert.py` as a base for the
  converter.
- **Z10. Two copy sources are wrong.** `tools/review/page_template.html` does not exist there (the templates
  are `asset_review.html` and `area_review.html`, and `build_page.py` is built around that game's font and
  intro, so this is a new tool). `test_play_journal.gd` is under `test/integration/` there.
- **Z11. Small scope items.** A hand-written random generator guards against a Godot upgrade while the engine
  version is pinned; say why it is kept or use the engine's. Method names (727) and `.gitignore` entries (683)
  are too detailed for a design. "Keyboard extras form 1 to 3" sits outside the control budget; mark it as
  for testing or drop it.
- **Z12. Housekeeping.** The title says "first mode" but the document covers four. Alternative T is listed
  before R and S. "The first ten come from the brief": the brief lists thirteen.

## Inventive-catalyst reviewer

### Major

**C1. "No throwaway work" traded against finding a misfit late** (lines 53-56, 154-157, 301-303, 605-611).
- Line 384 says feel is judged only by the owner, so arithmetic tests cannot find the misfit this risk is
  about.
- Resolution: in step 4, complete the ring and behind-the-ship adapters for drawing at placeholder quality
  and have the owner fly the one-enemy stage in all four views as a labelled "first look", not a sign-off.
  Those adapters and that stage grow into the real stages, so nothing is deleted.
- Risk: sprite scaling, turning and depth sorting move into step 4 and delay the first sign-off; the owner
  sees placeholders.

**C2. "Sign-off on real graphics" traded against paying for art in modes that may be rejected** (lines
112-116, 151-153, 170-172, 408-420, 427-428).
- Resolution: model the hull and each enemy once in Blender and make every view a camera preset, so a further
  view costs render time. Split sign-off into a keep-or-drop gate (approved hull, placeholder enemies) and a
  look gate (checklist item 8).
- Risk: two owner sessions per mode; small renders reduced to 15-bit may look worse than hand-made pixels;
  the one-model rule lapses if the owner picks Retro Diffusion.

**C3. A whole-journal hash gives strict checks at the price of changeability** (lines 200, 315-318, 302-303,
753).
- CUJ 3 promises the test "names what differs"; a hash can only say that something differs.
- Recorded input drifts once play rules change, so an old recording under new rules is a different flight.
- `replay_accept.py` copies a new recording, but nothing says who flies it; a session cannot.
- Resolution: store the expected journal as text and report the first differing event; generate the gating
  recordings from the policy bot on fixed seeds so re-recording is one command; keep owner-flown recordings as
  non-gating captures.
- Risk: more text in the repository; bot flights use fewer odd inputs; a one-command re-accept can hide a
  real regression unless the commit must carry the difference summary.

**C4. "No landing between parts" traded against a cheap retry** (lines 160-163, 333-334, 348-351, 365-366,
899).
- `ShipState` already crosses each part boundary, so a checkpoint per part costs almost nothing. But
  `part_start` carries no ship state, and `pg_four_part.rec` is one recording, so a rule change in part 1
  invalidates the recordings of parts 2 to 4.
- Resolution: snapshot `ShipState` and the seed at every `part_start` and write them to the journal; make
  each part separately replayable; state that the runner supports all three restart rules, so the owner's
  choice is a data setting and does not block step 5.
- Risk: a checkpoint at low shields can leave a boss unwinnable, so it needs a refill or floor rule, which is
  the owner's call.

### Nit

- **C5. The 256-wide field against look-ahead** (247, 439-440, 567-572). Play space is separate from the
  screen, so the side view could place the ship in the left third or lead the camera on a field wider than
  256. Do it only if the side sign-off reports cramped play.
- **C6. Repeatability limited to the same build and machine** (319-320). The limit comes from floating-point
  positions. Whole-number positions in sub-pixel units would remove it, at the cost of harder path maths.
  Justified only because changing later means re-recording everything.
