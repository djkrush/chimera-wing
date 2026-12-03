# Stage 9: Implementation Readiness Test

Target: `docs/designs/chimera-wing-godot-foundations.md`, lines 659 to 929 (the Detailed Implementation
Plan). Reviewers: implementation-readiness, codebase-details and style, each in a fresh context. Standard:
implementation-readiness-standard.

**Verdict: not ready to build from.** A session with no memory could build step 2 and most of step 1. Steps 3
and 4 name files but not their contents. 10 Blockers, 25 Majors, 14 Nits before removing overlaps.

## Implementation-readiness reviewer

### Blocker

- **R-B1. No data file has a format** (lines 738-743, 777-784, 797, 823). Every row gives a one-line topic.
  No field names, units or example exist for stages, missions, paths, patterns, enemies, bosses, guns, form
  roles, hulls, the registry or the recording. Step 3 writes the loaders before step 4 writes the files they
  load. Change: one worked example per file; put the stage, path and pattern formats in step 3.
- **R-B2. The play space has no numbers** (729-735). Missing: units, bounds per view, depth band width, the
  ring's size, the behind-the-ship projection and horizon height, whether positions are whole numbers or
  decimals, and whether pools hold objects or packed arrays. Change: a table of constants, the four
  projections, and the number type.
- **R-B3. The random generator is not named** (727). "Seeded 32-bit generator" fits several algorithms, and
  every stored replay depends on the choice. Change: name the algorithm and constants, and give one seed with
  its expected first values.
- **R-B4. No play values exist and no rule says who sets them** (777-784, 817, 819). Shields, speeds, gun
  rates, damage, enemy hit points, bullet caps, stage length, the wave list, the boss's program and the list
  of Planet 1 enemy types are all absent; "the stated share" and "the hard setting" are never stated. Change:
  give starting values or name their source.
- **R-B5. The Blender scripts have nothing to render** (802-803). No hull or enemy model is listed and no
  step makes one. Blender version, sprite sizes, bank frame count and camera angles are absent. Change: add
  the model files, who makes them, and a size table.

### Major

- **R-M1. Five "Copy" rows do not match the reference project.** `tools/test.sh` there is a 14-line wrapper
  around `test_fast.py`, where the deadline and result line live. `install_build.py` there does not export
  (another tool, not in the plan, does). `test_play_journal.gd` is under `test/integration/`. No page template
  exists to copy. The text-resources setting is in `project.godot`.
- **R-M2. Edits to `test_fast.py` and `build_stamp.py` are not specified** (689-690). The reference
  `test_fast.py` is over 850 lines; the plan gives no folder-to-group map and does not say what the content
  hash covers.
- **R-M3. The tag and branch points are ambiguous** (676-679). The working branch is
  `major-gameplay-improvement`, not `main`. Untracked review reports sit at the root; line 718 deletes only two
  other files.
- **R-M4. Input and form switching are undefined** (728, 744). No bit order, no default keys, no mapping of
  A, B and Select to fire, special and transform. One `transform` button implies a cycle whose order is
  unstated.
- **R-M5. Command lines are missing** (693-694, 752-753, 806-813): the stage id argument, the difference
  between the two play shortcuts, the bot choice, where the replay hash is stored, the page description
  format, where a page is published, and how the owner's choice gets back into `docs/decisions.md`.
- **R-M6. The placeholder export has no mechanism** (798-800): which sprites, how a console script writes
  files to disk, the sheet and name-list formats.
- **R-M7. Journal and event field names are absent** (737, 746).
- **R-M8. The HUD and the converter are described by topic only** (794, 801): no HUD positions, sizes or
  font; no rule for how the converter finds a "material" in a picture.
- **R-M9. Tests are topic lists, not cases** (754-765, 815-822). `test_budget.gd` asserts a wall-clock
  threshold with no measuring method or margin.
- **R-M10. Roadmap dispositions are left to the session** (708). Marking each `FUTURE.md` item dropped or
  kept is a product call with no rule.

### Nit

- "The same patch version" of Godot is never named.
- The reference `project.godot` also sets texture import defaults and enables the GUT plugin; the plan omits
  both.
- `clean_slate.gd` must be written new; the reference one is built on that game's systems.
- "Godot rules" and "gotchas" in `CLAUDE.md` have no source list.

## Codebase-details reviewer

### Blocker

- **K-B1. The journal as copied cannot produce the replay check** (722-723, 746-747, 752, 763-764). The
  reference `play_journal.gd` and `metrics_folder.gd` turn the journal off in any windowless run, test run or
  tool script, stamp every line with the wall clock, and write from a separate thread. So `bot_run.gd`,
  `test_replays.gd` and `test_view_independence.gd` would get no journal, and a hash over one would never
  repeat. Change: take the check over the simulation's own event list with tick numbers only; the journal
  adds the time and writes. Say how `bot_run.gd` writes its output.
- **K-B2. Step 1's exit check fails with the files as copied** (671-672, 689, 696). `test_suite_health.gd`
  asserts more than 20 test files and lists a folder this project lacks; step 1 has two test files.
  `test_fast.py` reads `data/world/world.json` unguarded and carries that game's area machinery. Change: list
  what is removed, and set the health test's folders and minimum count.

### Major

- **K-M1. `install_build.py` does not export** (691, 911), and hard-codes the other game's program name and
  shortcut name. Change: add the export command and preset name; name the program and paths.
- **K-M2. The text-resource setting is in the wrong file** (681-682). It belongs in `project.godot`. The
  reference export preset also depends on an include filter for `data/*.json` and an exclude filter; without
  the include filter the built game cannot read its data files. Change: state both filters, adding `legacy/*`
  to the exclusions, and the export path.
- **K-M3. `play_journal.gd` is tied to the reference game far beyond its event methods** (746). It uses five
  of that game's autoloads and six of its classes, names its file from that game's save id, and polls scenes.
  Change: say what is kept (turning on and off, the queue and writer) and what goes; fix the file-naming rule
  and the source of the 15-second summary.
- **K-M4. `metrics_folder.gd` edits are unspecified** (747): its readme text, environment variable name,
  save-version line and file-name pattern are all the other game's.
- **K-M5. `build_stamp.py`'s content list is unspecified** (690). It hashes the other game's files and reads
  a save version from a script this project does not have.
- **K-M6. The console export cannot reach most of what the first stages need** (798-799).
  - Reachable: `SPR` holds finished canvases for hulls (top and side, three forms, bank frames), enemies
    (five variants, top and side), enemy bullets, missiles and icons.
  - Not baked at all: player shots, explosions, engine flames and bullet glows are drawn at run time.
  - Baked late: bosses and capital ships are painted only when first drawn, per size and planet.
  - Change: give the exact list of `SPR` entries and which hull; state that shots and effects have no
    placeholder sprite and that bosses are out of scope; give the list format and the download method.
- **K-M7. The `js-final` tag has no commit** (676-677). The checkout is `major-gameplay-improvement` at
  `aee5856`; `docs/` and the root report files are untracked.
- **K-M8. `build_page.py` has nothing generic to keep** (806). It is 45 lines that fill five markers in a
  hand-written page and fails without the other game's font and intro data. Change: mark it Create and
  specify the page description and how a choice is recorded.

### Nit

- **K-N1. Project settings are not named by key** (681). All exist in 4.7: viewport width 256 and height
  224; window override 1024 x 896; stretch mode `viewport`, aspect `keep`, scale mode `integer`; default
  texture filter nearest; snap transforms and vertices to pixel; rendering method `gl_compatibility`;
  physics ticks 60; physics interpolation off. Also needed: the GUT plugin entry and texture import defaults.
- **K-N2. Small mismatches** (683, 688, 748). `.claude/worktrees/` is already ignored. `metrics.json` needs
  `capture`, `decided` and `why`.
- **K-N3. The playtest-report skill** (814) names a test, `test_playtest_report.py`, that the plan omits.

### Checked and sound

- Moving `index.html` and `js/` together keeps the browser game runnable: all 28 scripts load by relative
  path and nothing in `js/` names its own location.
- `godot.sh`, `godot.cmd` and `.gutconfig.json` carry nothing specific to the other game.

## Style reviewer

### Blocker

- **Y9-B1.** Step 3's exit check and `test_view_independence.gd` need a view; the stage view arrives in step 4.
- **Y9-B2.** Step 3 needs a stage, an enemy, a ship, a bullet and a recording; none is created until step 4.
- **Y9-B3.** Step 1 registers autoloads created in step 3; `main.gd` opens a list created in step 4;
  `clean_slate.gd` resets systems that do not exist yet.

### Major

- **Y9-M1.** Lines 919-920 claim every simulation script has a unit test and every owner tool has a tool
  test; the tables do not bear that out.
- **Y9-M2.** "The stated share", "fails the hard setting" and "under budget" give no numbers; lines 819 and
  898 measure different things under one name.
- **Y9-M3.** "Its three promises" and "the boss clock" are not defined.
- **Y9-M4.** "The eight-point sign-off checklist" and "without the boss item" give no section pointer.
- **Y9-M5.** "Completed for drawing", "Side cases" and "The capture switch and why" are too thin to build from.
- **Y9-M6.** "Mode", "view" and "stage" are used for one thing; "behind-the-ship" becomes `chase` and
  `mode7_ground` in file names.
- **Y9-M7.** `play.cmd`, `Play Chimera Wing.cmd` and `play/modes/*.cmd` all "start a stage".

### Nit

- Line 665 repeats 661. "A known 4.7 export fault" does not say what the fault is. "Copy, rewrite" is not
  defined. The handover missions do not say whether they lead into the boss stages. No PowerShell form is
  given for the Godot commands. "One song or none" could read as a build task.
