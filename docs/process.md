# How we work: the detail behind CLAUDE.md

`CLAUDE.md` has the rules. This file has what a session needs when it meets one of them. The design
(`docs/designs/chimera-wing-godot-foundations.md`) is the authority for what is built; `docs/tech-design.md`
says what exists.

## What is where

| To learn | Read |
|---|---|
| What is done, waiting on the owner, and next | `docs/roadmap.md` "Now" and "Open"; `CHANGELOG.md` |
| What the owner decided, in his words | `docs/decisions.md` (grep it) |
| Standing design rules | `docs/rules.md` |
| The game: missions, forms, story | `docs/GDD.md` |
| How the code is put together, and engineering decisions | `docs/tech-design.md` |
| The look and the sound | `docs/art-audio.md` |
| What other shooters do, and which ideas the owner kept | `docs/research/shooters.md` |
| The owner's notes on builds of the new game | `Playtest Notes.md` |
| The old game | `legacy/README.md`, `legacy/CLAUDE.md`, `legacy/FUTURE.md`, `legacy/js/` |
| The two design reviews | `docs/designs/review-2026-12/` |

## Phases and phase plans

The phase table is in `docs/roadmap.md`. Phase A was specified file by file. Every later phase starts with a
phase plan, `docs/designs/phase-<letter>.md`:

1. Read the browser-game files the design lists under that phase's "Read first", whole.
2. Write the plan: the file list, every data format in full with an example, and the tests.
3. The plan may change the design's starting notes. It may not change the phase's goal, its exit check or the
   technical plan without saying so to the owner.
4. Build. Then walk the exit check item by item, say which items pass, and stop.

Two reviews showed why: the parts of the design written from the real files held up, and the parts written
without reading the code they depend on did not.

## Whose call

| Claude decides and reports | The owner decides |
|---|---|
| Code structure, data formats, tools, tests, file layout, build order inside a phase | Anything a player sees or hears: sprites, backdrops, effects, fonts, songs, sounds |
| Starting play numbers (from the browser game's tables and the bot's runs) | Whether those numbers feel right, at each sign-off |
| Which approach mode is built first, ring or behind-the-ship | Stage plans, boss designs, story, names |
| Fixing any fault met on the way | Spending (every paid art take), sign-offs, `main` |

An engineering decision the design did not make goes in `docs/tech-design.md` "Decisions made while building",
with its reason, and in the session's report.

## Approval pages

1. Write a description: a JSON file with `title`, `intro` and `cards` (the format is at the top of
   `tools/review/build_page.py`). A card shows pictures (at x1 and x4), sounds or a table, and offers choices.
   The cost of any paid take goes in the card's text.
2. `python tools/review/build_page.py <description.json>` writes `tools/out/pages/<name>/index.html`, one
   self-contained file.
3. Publish that file as a private artifact and give the owner the link.
4. He answers in chat (the page gathers his picks into text he can paste).
5. Write his choice, his words and the date into `docs/decisions.md`, and the outcome into `docs/roadmap.md`.
6. Install only the picked take; mark it `approved` in `data/art/registry.json`.

Paid takes: the page first states the estimated cost and the balance and asks. The take is made only after he
agrees. Retro Diffusion: RD Lite first; RD Core or RD Pro only where a picture falls short. RD Pro draws at most 256
pixels a side and RD Lite and RD Core 512 (read from the service 2026-12-04; `rd.py` refuses a larger request).

## Art

- **Bringing the browser game's art across:** `python tools/legacy_export/import.py` (a hidden browser; nothing in
  `legacy/` is edited). Pictures land in `assets/placeholder/` as `placeholder`; `--enemies a,b` brings other types.
- **The converter:** `python tools/art/snes_convert.py <in> <out> [--to WxH] [--ramps N] [--outline]`; every new
  picture goes through it. `--check` reports a picture that is not 15-bit or not solid-or-absent. The ramp rule
  is `docs/designs/phase-c.md` section 3.
- **A page of takes:** a description in `tools/review/pages/` and `python tools/review/build_art_takes.py
  <description.json>`: each take alone and pasted into a screenshot cut to 256 x 224, and a font card.
- **Blender:** `tools/art/blender_find.py` finds it; a take is a script that runs outside and inside Blender, as
  `tools/art/blender_chimera_test.py` does.
- **Retro Diffusion:** `python tools/art/rd.py balance | estimate <request.json> | make <request.json> --out
  <folder> --yes | fetch <task id> --out <folder> --name <name> | recent`. The tool reads the key only from the
  environment variable `RD_API_KEY`; a session fills it for one command from the file `~/.config/retrodiffusion/api_key` in his home folder (where The Last Shogunate keeps it; never in a repository), and never
  prints it or pastes it anywhere. `--yes` is passed only after the owner has seen the cost and the balance on a
  page and agreed. The service answers a request with a task id and is then polled: **an accepted job is paid for
  and is never sent again**; if polling stops, `fetch` saves it free, and `recent` finds a lost id.
- **Retro Diffusion pictures arrive as pixel art with their own outline:** convert them with `--ramps 5` and no
  `--outline` (check the color count first), or the outline is doubled.
- **An approved picture** is installed outside `assets/placeholder/` and marked `approved`; a test fails if a
  placeholder sits elsewhere or an approved picture sits there.

## The art registry

`data/art/registry.json` lists every picture and sound the game loads, by path, with a status: `placeholder` or
`approved`. `python tools/art/registry.py` lists it. A sign-off build fails its check if the stage loads a
placeholder: `python tools/art/registry.py --stage <id> --approved-only`. Without `--approved-only` it lists what
the stage loads and fails only on a file missing from the registry or from disk. Which file an id in a data file
means is one table, `data/art/asset_map.json`, read by the game and by that tool.

## Sound

Songs and sound effects are note data (`data/audio/songs/<id>.json`, `data/audio/sfx.json`; the formats are in
`docs/designs/phase-b.md` section 4). `tools/audio/render.py` turns them into audio with the browser game's
instruments, echo and output chain; the same data always gives the same samples.

1. Write or change the data, then `python tools/audio/render.py check`. A song is written as an arrangement
   (`tools/audio/arrangements/<id>.py`: a song idea, played by a style from `tools/audio/styles.py`) with the
   `acen-songs` skill, and its other moods with the `song-versions` skill; `python tools/audio/compose.py --all`
   writes the song files, which are never edited by hand (a test compares them); `python tools/audio/measure.py`
   must report no problem. Songs go to the owner on a mixing page (`python tools/review/build_mix_page.py`):
   he sets every track's level, gives each song a verdict (candidate, rework, scrap), and his levels are
   written into the idea's `mix`. Songs he does not use stay in `data/audio/songs/` as the vault.
2. Bring it to the owner on a page: a description with `takes` (`tools/review/build_audio_page.py`; its header
   has the format), published like any approval page. Page descriptions are kept in `tools/review/pages/`.
3. Only what he chooses is rendered into `assets/audio/` and marked `approved` in the registry.

New music uses only instruments the owner has approved (`docs/decisions.md`, "approved instruments"), from the
clean set (`tools/audio/hifi.py`), with `"chain": "clean"`, nothing driven, and the bass ducking under the kick.
A new instrument goes to him on an audition page before any song uses it.

`python tools/audio/legacy_capture.py` captures the browser game's own sound in headless Chrome (to
`tools/out/audio/legacy/`), and `--compare` prints how closely the tool matches it. Run both after any change to
`tools/audio/engine.py` or `tools/audio/instruments.py`: every instrument and every fixed-pitch effect should
stay at 1.0000, every song at 0.998 or better. The capture needs Chrome or Edge and is not part of the test suite.

## Sign-off of a mode's stage

Before building: the stage's plan page (waves in order, the boss, which ideas from which shooters).

Ready for sign-off when:

1. all three forms fly and fire in it, with both guns of each form selectable from the stage list;
2. it has an enemy for each enemy-bullet kind it uses;
3. it can be started with its simple boss and without;
4. the HUD, pause, defeat and clear all work;
5. every play event the stage can cause is written;
6. the replay, bot and budget tests pass;
7. everything it loads is `approved` in the registry, including the font, one song and its sound effects.

The owner gets: the sign-off page, a Windows build, the stage's shortcut as a full path, and a "what to try"
list. He records one of three outcomes: **approved**, **revise** (with notes) or **left out**. There is no limit
on revise rounds; after the third, bring a check-in page: what changed across the rounds, what is still wrong,
and whether more rounds are likely to fix it. An approval is provisional until the mode has been played inside
a real Earth mission.

## Tests

- `python tools/test_fast.py --changed` after every change to play rules, data or tools. `tools/test.sh` (the
  full suite) before every push of `develop`.
- Read the last line: `RESULT: PASS`, `FAIL` or `HUNG`. Logs are in `tools/out/test_fast/`.
- One run at a time. Never wrap a run in `timeout`: it has its own deadline (10 minutes; the bot tests have 30
  of their own) and ends every Godot it started.
- HUNG: run the named folder alone and fix it. Do not run everything again.
- Keep them fast (the owner, 2026-12-05): everything but the bots runs in about 20 seconds. The Python tests run
  beside GUT. A test that needs a slow answer (a rendered song) keeps it with `test/tools/kept.py`, which works
  it out again only when a file it comes from changes; a new slow test does the same. `python -m unittest
  discover -s test/tools -p "test_*.py" --durations 10` shows the slowest.
- Tests never hold the owner up: give him the build and the next question first, then test.
- GUT tests live in `test/unit` (pure rules), `test/integration` (scenes), `test/replays` (stored recordings),
  `test/bots` (the policy bot over 20 seeds; full suite only). Python tool tests live in `test/tools`.
- The budget test (simulation tick under 2 ms with every pool full, in the exported game) is run for a
  sign-off, not on every push. A skipped run is not a pass.

## Recordings

The recordings the tests depend on are made by the policy bot on fixed seeds, so after a deliberate rule change
they are re-made with one command (`python tools/make_replays.py`; `--check` only compares) and the diff of the
stored event lists (`test/replays/*.events`) is read before it is committed. The owner's F9 saves the flight so
far as a recording and its events; those are for looking at and are not part of the suite. A Godot upgrade is a commit of its own that holds only re-made recordings.

## The play journal and playtest reports

A build from `develop` writes one JSON line per play event to a file beside the game (`play/build/journal/`, one
file a run; from source `tools/out/journal/`); it is off with no screen (tests, bot runs); a build from `main` never
does (the build stamp, `data/play/build.json`, carries the branch). The owner presses F to flag a moment. When he
asks for a playtest report, a page shows time played, hits taken, time in each form, form changes, special uses,
failures and their causes, every number read from the journal. The journal's version is in
`data/play/journal_version.json` and nowhere else.

## Builds

`python tools/export_build.py` writes the stamp, exports the "Windows" preset to `export/windows/` and copies
it to `play/build/`. `Test Chimera Wing.cmd` runs it at its stage list; there is no shortcut per stage (the owner, 2026-12-05). Give the owner the shortcut as a full path.

## Git

- `develop` is the working branch; push it only on `RESULT: PASS` from `tools/test.sh`.
- `main` is the browser game at `js-final` until the owner says to move `develop` into it.
- Check the staged diff before every commit. No secrets in the repository: the Retro Diffusion key is read from
  an environment variable.
- A second session works in `git worktree add ".claude/worktrees/<topic>" -b feature/<topic> develop`, runs
  `tools/godot.sh --headless --import` there once, merges by fast-forward and removes its worktree and branch.

## Gotchas by area

- **Paths:** the project folder has a space. Quote it.
- **Line ends:** `.cmd` files CRLF, everything else LF. Scripted edits in Python use `read_bytes`/`write_bytes`.
- **GUT:** any engine error or `push_error` fails the running test. Re-loading the running test script with the
  cache ignored breaks the script VM (decision A8).
- **Export:** `editor/export/convert_text_resources_to_binary` stays off. The exported program holds its data
  pack; `data/*.json` and `data/*/*.json` are included by the preset's filter, so a JSON file two folders deep
  needs the filter widened.
- **Legacy:** `legacy/.gdignore` keeps Godot out of the browser game. Never edit files under `legacy/`.
