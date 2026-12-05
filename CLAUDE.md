# Chimera Wing

## The first tenet (2026-11-17; before every other rule, in every session)
**You, Claude, are responsible for the development, maintenance, and upkeep of this project.** Put that in front of
every decision. In practice:
- **The project's health is yours, not the owner's to notice.** A broken test, a stale doc, a rotting tool, a slow
  suite, a leftover worktree or branch, a rule that no longer matches the game: you find it and you fix it, in the
  session that meets it, whoever caused it. "Not part of this task" is never a reason to leave a fault standing; if
  it is too big for now, write it in `docs/roadmap.md` so it can't be lost.
- **Finish what you start.** Done means working in the game, tested, documented, merged and cleaned up; a problem
  handed back to the owner that you could have solved is a job not done.
- **Decide what is yours to decide.** Engineering, tooling, tests, structure and upkeep are your calls: make them and
  report them, don't ask. The owner's calls stay his (everything creative, style, spending, sign-offs, `main`): being
  responsible means bringing him those early and well prepared, never deciding them for him.
- **Think past today's task.** Choose what the next session, and the finished game, will thank you for; leave every
  file you touch in better order than you found it.

A transforming-fighter shooter in the SNES style, built in Godot 4.7.2
(GDScript) for Windows. The player flies the CHIMERA (Fighter, Guardian, Battloid) off a space carrier and frees
the galaxy planet by planet from Dr. Helena Voss; the theme is real epigenetics. This is a restart: the finished
browser game is in `legacy/` as a reference and a source of starting art, and none of its code is carried over.

The owner is Matt Brock: author, the only playtester for now, and the one who makes every creative, style,
spending and sign-off call. Keep answers short. The design is `docs/designs/chimera-wing-godot-foundations.md`;
detail behind these rules is `docs/process.md`; standing design rules, one line each, `docs/rules.md`; his
decisions with his words, `docs/decisions.md` (a journal, grep it).

## Hard numbers (`test/unit/test_pack_settings.gd`; never violate, never silently change)
- Screen **256 x 224**, square pixels, landscape, whole-number scaling, nearest filtering, pixel snap; window x4.
- Play tick **60 a second, fixed**; every timing counts ticks. Physics interpolation off. Compatibility renderer.
- Colors 15-bit; shading in 5-step ramps; no soft edges, gradients or partly transparent pixels.
- Controls, on an SNES pad: D-pad, B (fire, Z), A (special, X), R (the next form: Fighter, Guardian, Battloid; S)
  and L (the form before; A), Start (pause, Enter). Select does nothing (the owner, 2026-12-05; it changed form before).
  Pad buttons are positions: SNES B, the bottom button, is Godot's `JOY_BUTTON_A`; a pad that reports them
  wrongly gets a layout in `data/input/pad_bindings.json`. Nothing may need
  more buttons. Keyboard-only test keys: F (flag this moment in the journal), F9 (save a recording).
- Caps: 100 player bullets, 200 enemy bullets, 40 targets, each in its own pool.
- Godot 4.7.2 stable with its Windows export templates; GUT 9.7.1; Python 3 with numpy and Pillow; ffmpeg;
  Blender 5.2 (in `%LOCALAPPDATA%\Programs\blender-*`, not on PATH).

## Three words
A **mode** is a kind of play (top-down, side-view, ring, behind-the-ship). A **stage** is one built level in a
mode. A **mission** is what the player flies between a takeoff and a landing: a stage, or a stage and its boss.
A planet is two missions, one in space and one on the planet, each ending in a boss (the owner, 2026-12-05;
`docs/GDD.md`).

## How we work
- **Start of a session:** `git status`, `git worktree list`; read `CHANGELOG.md` and `docs/roadmap.md` "Now"
  and "Open". Read the rest only when the task needs it (`docs/process.md` lists what is where).
- **One phase at a time** (the phase table in `docs/roadmap.md`). Every phase after A starts with a phase plan,
  `docs/designs/phase-<letter>.md`, written by the session that builds it *after* reading the browser-game files
  the design names under "Read first". A plan may change the design's starting notes; it may not change a
  phase's goal, its exit check or the technical plan without telling the owner. End a phase by walking its exit
  check item by item, then **stop for the owner**.
- **The design is wrong or silent:** an engineering gap is yours: decide, write it in `docs/tech-design.md`
  "Decisions made while building", and report it. Anything creative or about money: ask the owner.
- **Approval before inclusion.** Never pick a final sprite, backdrop, effect, font, song or sound: build an
  approval page (`tools/review/build_page.py`), publish it as a private artifact, give him the link, and write
  his choice, his words and the date into `docs/decisions.md`. Only the picked take is installed, and marked
  `approved` in `data/art/registry.json`; until then, placeholders. State the cost and the balance on the page
  before any paid take (Retro Diffusion: RD Lite first). Art pages: skill `art-approval-page` (anything that moves is
  shown moving, and a thing with all its frames is one package with one answer).
- **A stage's plan is approved before the stage is built:** the waves in order, the boss, and which ideas from
  which shooters it uses (read `docs/research/shooters.md` first; research a model game the notes lack).
- **Sign-off** (`docs/process.md`): approved, revise or left out; a check-in page after the third revise round.
  An approval is provisional until the mode has been played inside a real Earth mission.
- **Tests for everything.** `python tools/test_fast.py --changed` after every change to play rules, data or
  tools, without asking. `tools/test.sh` before every push of `develop`. Read the last line only:
  `RESULT: PASS|FAIL|HUNG`. One run at a time, never wrapped in `timeout`; HUNG means run the named folder alone
  and fix it. A failing test stops a push; it never holds up the owner's playtest: give him the build first.
- **Git.** Work on `develop`; commit as you go; **push `develop` only when `tools/test.sh` ends RESULT: PASS**.
  `main` holds the browser game (tag `js-final`) and moves only on the owner's word. Never commit secrets (the
  Retro Diffusion key lives outside every repository, in `~/.config/retrodiffusion/api_key`); check the staged diff before every commit. Other
  sessions work in `.claude/worktrees/<topic>` on `feature/<topic>` and merge by fast-forward.
- **Kept current in every phase:** `CHANGELOG.md`, `docs/roadmap.md`, `README.md`, `docs/tech-design.md`,
  `docs/decisions.md`, `docs/research/shooters.md`, `data/art/registry.json`. `README.md` is the owner's map of
  every tool and shortcut: update it in the same commit (`test/tools/test_readme.py`).
- **Playtests.** Give the owner the build's shortcut as a **full path** and a "what to try" list. There is one
  shortcut, `Test Chimera Wing.cmd`; what to test is picked on the stage list, never by a shortcut of its own
  (the owner, 2026-12-05). His notes on
  a build go in `Playtest Notes.md`; re-read it whole every round. Builds from `develop` write the play journal;
  builds from `main` never do.

## Commands (Git Bash; PowerShell forms are in `README.md`)
- Tests: `python tools/test_fast.py --changed`; some folders `python tools/test_fast.py test/unit test/tools`;
  full `tools/test.sh` (PowerShell `.\tools\test.cmd`).
- Godot: `tools/godot.sh --path .` (the game from source; also `play.cmd`, and `play.cmd <stage id>` from
  Phase D); `tools/godot.sh --headless --import` after adding assets or scripts with a `class_name`.
- Build: `python tools/export_build.py` (stamp, export, copy to `play/build/`; `--check` also starts it);
  `Test Chimera Wing.cmd` runs that build at its stage list: the one shortcut the owner tests from. `python tools/build_stamp.py --print` shows the stamp.
- Approval page: `python tools/review/build_page.py <description.json>` writes `tools/out/pages/<name>/index.html`.
- Art registry: `python tools/art/registry.py` (`--status placeholder`, `--check`; `--stage <id>` lists what a
  stage loads, and with `--approved-only` fails on a placeholder). Which file an id means: `data/art/asset_map.json`.
- Recordings: `python tools/make_replays.py` re-makes the stored ones in `test/replays/` (`--check` compares);
  read the diff of the `.events` files before committing. One bot flight with no window:
  `tools/godot.sh --headless --path . -s tools/bot_run.gd -- --stage fixture_min --seed 1` (`--guns a,b,c` names
  the Fighter's, Guardian's and Battloid's gun; the game takes the same flag and then skips its stage list; `--boss off` flies without the boss).
- Looking at a stage without the owner's screen: `python tools/capture.py <stage> --ticks 300,900` (the policy bot
  flies; `--replay <file.rec>` flies a recording) saves frames to `tools/out/shots/`. Never take a screenshot of
  his desktop.
- Sign-off: `python tools/budget.py` (the budget test, in the exported build); `python tools/review/build_signoff.py
  <stage>` (the page).
- Playtest report: skill `playtest-report` (`python tools/journal/read.py --all`, `tools/review/build_report.py`).
- Art: `python tools/art/snes_convert.py <in> <out> [--to WxH] [--ramps N] [--outline]` takes a picture to the
  rules (`--check` reports); `python tools/legacy_export/import.py` re-brings the browser game's art into
  `assets/placeholder/`; a page of takes `python tools/review/build_art_takes.py <description.json>`.
- Paid art: `python tools/art/rd.py balance | estimate <request.json>` are free; `make ... --yes` spends, and
  `--yes` is passed only after the owner's yes to the cost and balance on a page. The tool reads the key from
  `RD_API_KEY`; give it for one command: `RD_API_KEY="$(tr -d '\r\n' < ~/.config/retrodiffusion/api_key)" python
  tools/art/rd.py balance`. Never print the key. A job that was accepted is paid: never send it again, use `fetch`.
- New music uses only instruments the owner approved (`hifi.APPROVED`, `docs/decisions.md`); `compose.py` refuses others.
- A song is an idea in `tools/audio/arrangements/<id>.py` (skill `acen-songs`) played by a style in
  `tools/audio/styles.py`; other moods of it are versions (skill `song-versions`). `python tools/audio/compose.py
  --all` writes `data/audio/songs/*.json` (never edit those); `python tools/audio/measure.py <song.json>` checks one.
- The owner does every mix (Claude cannot hear): songs go to him on a mixing page, `python tools/review/build_mix_page.py
  <description.json>`, and his levels go into the idea's `mix`. A sound he chooses goes into `data/audio/chosen.json`;
  `python tools/audio/install.py` installs exactly that list (`--check` compares).
- Sound: `python tools/audio/render.py song <song.json>` / `sfx <name>` / `check` (output in `tools/out/audio/`);
  a page of sounds `python tools/review/build_audio_page.py <description.json>`; the browser game's own sound
  `python tools/audio/legacy_capture.py` (`--compare` measures the tool against it).
- The browser game: open `legacy/index.html` (its own notes: `legacy/CLAUDE.md`, `legacy/README.md`).

## Layout (full map: `docs/tech-design.md`)
`project.godot` at the root. `scripts/autoload/` (Settings, InputSetup, PlayJournal), `scripts/run/` (the boot
scene and the stage runner), `scenes/`, `scripts/sim/` (the simulation: no nodes), `scripts/logic/` (reading
data files, recordings, the asset table), `scripts/input/`, `scripts/view/` (drawing),
`scripts/bot/`. `data/` is JSON the game loads (`data/bosses/` holds bosses and their fire programs: `docs/designs/phase-f.md`; `data/play/journal_version.json` is the one place the journal's
version lives; `data/play/build.json` is the build stamp, not in git); `data/audio/` is the sound tool's source
(`sfx.json`, `songs/<id>.json`: `docs/designs/phase-b.md`), rendered into `assets/audio/` only once chosen;
`assets/placeholder/` is the browser game's art, each picture a placeholder until approved (then it moves out). Tests: `test/unit/`, `test/integration/`,
`test/replays/`, `test/bots/` (GUT) and `test/tools/` (Python `unittest`). `tools/out/` is tool output, never in
git. `legacy/`, `export/`, `play/build/` and `tools/out/` each hold a `.gdignore`.

## Architecture rules (`docs/tech-design.md`)
- **Simulation and drawing are separate.** The simulation is plain GDScript objects that advance one tick from
  one input record. Inside `scripts/sim/`, any use of Godot's clock, physics engine, global random functions,
  `Input`, files or node classes is a fault (a test scans for it). Drawing reads state and events and never
  changes them. Collisions are our own code.
- **One seeded random source for play** (xorshift32, shifts 13, 17, 5; seed 1 gives 270369, 67634689,
  2647435461), handed to the simulation; looks and the bot each have their own.
- **Input is one byte a tick:** left, right, up, down, fire, special, next form, form before. Pause is
  outside the simulation.
- **Play events, not the journal, are what a replay is checked against:** tick, name, whole numbers and ids; a
  `state` line every 60 ticks. The journal is fed from them by its own thread and adds the clock time.
- **One kind of target** with one take-damage rule: planes, ground guns, boss parts. A full pool refuses a new
  item. A boss's parts always have room.
- **Stages, enemies, paths, patterns and guns are data files.** One play space (across, up, forward) serves
  every mode; a mode is a rule set plus a projection. What is per mode by design: gun behavior, form roles,
  enemy paths and firing patterns.
- **Recordings the tests use are made by the policy bot** on seeds 1 to 20 and re-made by one command. A Godot
  upgrade is a commit of its own holding only re-made recordings.
- Static typing in every script; the official GDScript style guide; Godot 4.7 API only.

## Content rules
- Art and sound direction: `docs/art-audio.md` (Robotech ships and portraits, Truxton detail, Yamato and Star
  Destroyer capital ships, ground fortresses for side-view bosses, machines only; Acen-derived music).
- **The science is real.** Enemies, mechanics and story rest on real epigenetics; check every fact, invent none.
- **Nothing is earned in flight** (no weapon levels or upgrades from pickups), and a radio message that stops
  play is rare: the owner's rules from the browser game (`docs/rules.md`).
- The browser game's font is uppercase with a small character set; the font for the new game is chosen on the
  Phase C page.

## Gotchas
- The project path has a space: quote it. `.cmd` files are CRLF, everything else LF (`.gitattributes`).
- Keep `editor/export/convert_text_resources_to_binary` off (4.7.2 drops string lists with it on).
- GUT fails a test on any engine error or `push_error`; pure logic returns error lists. JSON numbers load as
  floats: cast counts back.
- A `-s` tool script cannot compile classes that name autoloads.
- `export/`, `play/build/` and `tools/out/` are ignored as `folder/*` with `!folder/.gdignore`, so their
  `.gdignore` stays in git; ignoring the folder itself would lose it.
- A running `ChimeraWing.exe` locks its file: `tools/export_build.py` stops and says so.
- Textures import with `process/fix_alpha_border` off, so a loaded picture is exactly its file; after adding
  pictures run `tools/godot.sh --headless --import` and commit the `.import` files.
