# Chimera Wing

A transforming-fighter shooter in the SNES style, being rebuilt in Godot 4.7 for Windows. You fly the CHIMERA
(Fighter, Guardian, Battloid) off a space carrier and free the galaxy planet by planet from Dr. Helena Voss.

The game is being rebuilt in Godot. What runs today (Phase F, approved 2026-12-05) is a stage list with two stages:
ORBIT PATROL, the top-down stage, and BOSS: METHYL PICKET, the capital ship flown over, both in the art and sound you approved, with the CHIMERA in its three forms, two guns a form and the bomb. The block-drawn proving stages are test stages; a build's list no longer shows them. Controls: arrow keys or D-pad to move, Z or the
pad's B to fire, X or the pad's A for the special, S or the pad's R for the next form and A or the pad's L for the one before, Enter or Start to pause. The plan and what is waiting on you are in `docs/roadmap.md`.

The finished browser game is in `legacy/`. Open `legacy/index.html` in a browser to play it; its own guide is
`legacy/README.md`.

## Matt's map

Run these from PowerShell in the project folder, `C:\Users\matth\Projects\Chimera Wing`.

### Play

| What | How |
|---|---|
| Run the game from source | `.\play.cmd` |
| Run one stage | `.\play.cmd <stage id>` opens the stage list on that stage: `orbit_patrol`, `boss_methyl_picket`, or from source the block-drawn proving stages `fixture_boss` (a test boss that holds still, no music), `fixture_ship` and `fixture_min` |
| Choose the stage, its boss and each form's gun | The STAGE LIST the game opens on: up and down pick a row, left and right change it (the stage; BOSS ON or OFF; each form's gun), fire (Z, or B on the pad) on START flies. There is no hangar yet |
| Pause, start again, or go back to the list | Start (Enter): RESUME, RESTART, STAGE LIST, picked with the D-pad and fire. The FAILED and CLEAR panels offer the same two ways on |
| Find the build number | Pause (Enter, or Start on the pad): it is under the PAUSE panel, and at the foot of the STAGE LIST, as `BUILD <commit> <date>` |
| Use the special (the bomb, two a stage) | A on the pad, X on the keyboard |
| Change form in flight | R on the pad or S on the keyboard: Fighter, Guardian, Battloid, Fighter. L on the pad or A on the keyboard: Fighter, Battloid, Guardian, Fighter. (C still works as R; Select does nothing) |
| Watch the bot fly it | `.\tools\godot.cmd --path . -- --bot` (add `--guns twin,spread,laser` to name the Fighter's, Guardian's and Battloid's gun) |
| Run the last build | Double-click `Test Chimera Wing.cmd` and pick what to test on its stage list |
| Make a build | `python tools\export_build.py` (add `--check` to have it start the build for two seconds) |
| Play the browser game | Open `legacy\index.html` |

### Tell Claude what you saw

| What | Where |
|---|---|
| Notes on a build | `Playtest Notes.md`, under that build's heading: making a build adds the heading for you (any form; press F in the game to flag a moment in the journal) |
| A moment worth keeping | Press F9 in the game: the flight so far is saved as a recording (`play\build\recordings\`, or `tools\out\recordings\` from source) that Claude can replay exactly |
| Choices on a page Claude sends | Pick on the page, press "Copy my answers", paste into the chat |
| A playtest report | Ask Claude for one: a page of what the build's journal recorded (time played, hits and what caused them, time in each form, failures, your F flags) |

### Read

| What | Where |
|---|---|
| What is done, what is waiting on you, what is next | `docs\roadmap.md` |
| What changed | `CHANGELOG.md` |
| What you have decided | `docs\decisions.md` |
| The game | `docs\GDD.md` |
| The design this is built from | `docs\designs\chimera-wing-godot-foundations.md` |

## Every tool

Git Bash forms are in `CLAUDE.md`. You should never need the ones marked "Claude".

| Tool | What it does | PowerShell |
|---|---|---|
| `play.cmd` | Runs the game from source; with a stage id, starts that stage | `.\play.cmd` |
| `Test Chimera Wing.cmd` | Runs the last exported build in `play\build\` at its stage list: the one shortcut for testing | double-click |
| `tools/export_build.py` | Writes the build stamp, exports the Windows build to `export\windows\`, copies it to `play\build\`. Stops with a message if the export templates are missing or the game is running | `python tools\export_build.py` |
| `tools/build_stamp.py` | Writes `data\play\build.json`: commit, date, branch, journal version, a hash of the data files. Claude | `python tools\build_stamp.py --print` |
| `tools/test_fast.py` | The test command. `--changed` runs the tests that guard what changed; `--full` runs everything. The last line is `RESULT: PASS`, `FAIL` or `HUNG`. Claude | `python tools\test_fast.py --changed` |
| `tools/test.sh`, `tools/test.cmd` | The full suite (they call `test_fast.py --full`). `develop` is pushed only when this passes. Claude | `.\tools\test.cmd` |
| `tools/godot.sh`, `tools/godot.cmd` | Find and run Godot 4.7 with any arguments. Claude | `.\tools\godot.cmd --path .` (add `-e` for the editor) |
| `tools/godot_path.py` | Where Godot is and which version, for the Python tools. Claude | `python tools\godot_path.py` |
| `tools/review/build_page.py` | Builds an approval page (pictures at x1 and x4, sounds, tables, choices) from a short description. Claude publishes it and sends you the link | `python tools\review\build_page.py <description.json>` |
| `tools/art/registry.py` | Lists every picture and sound the game loads, with its status: placeholder or approved. `--stage <id>` lists what one stage loads; with `--approved-only` it fails if any of it is still a placeholder (the check before a sign-off) | `python tools\art\registry.py` |
| `tools/make_replays.py` | Re-makes the recordings the tests replay (the bot flies each stage on fixed seeds); `--check` says whether a fresh flight still matches what is stored. Claude | `python tools\make_replays.py --check` |
| `tools/bot_run.gd` | One bot flight of a stage with no window; writes the recording and its list of play events to `tools\out\bot\`. Claude | `.\tools\godot.cmd --headless --path . -s tools/bot_run.gd -- --stage fixture_min --seed 1` (`--guns a,b,c` names the three forms' guns; `--boss off` flies a stage without its boss) |
| `tools/capture.py` | Frame capture: saves frames of a stage with the bot flying, or of a stored recording, to `tools\out\shots\`, so Claude can look at a stage without your screen and a sign-off page can show it. Claude | `python tools\capture.py fixture_boss --ticks 60,560` |
| `tools/review/flight_gif.py` | A moving picture of a stretch of a flight for an approval page: the game itself, captured every few ticks and joined (`<stage> --from 9000 --to 10300 --step 8 --name boss_fight`), into `tools\out\shots\`. |
| `tools/journal/read.py` | The journal reader: what the build's play journal recorded, as numbers (flights, time, hits and their causes, time in each form, failures, F flags). Claude | `python tools\journal\read.py --all` |
| `tools/review/build_report.py` | Builds the playtest report page from the journal reader's numbers. Claude publishes it and sends you the link | `python tools\review\build_report.py --build <commit>` |
| `tools/budget.py` | The budget test, run for a sign-off: starts the build with every pool full (100 of your bullets, 200 enemy bullets, 40 targets) and checks one tick of play takes under 2 ms. Claude | `python tools\budget.py` |
| `tools/review/build_signoff.py` | Builds a stage's sign-off page: the seven sign-off items, each with its evidence from the recordings, the data and the tests, and your three outcomes. Claude publishes it and sends you the link | `python tools\review\build_signoff.py <stage id>` |
| `tools/legacy_export/import.py`, `tools/legacy_export/export.js` | Brings the browser game's finished pictures across as the new game's starting art: opens it in a hidden Chrome and writes the CHIMERA, Earth's enemies and the font into `assets\placeholder\`, all marked placeholder, plus a screenshot for approval pages. Claude | `python tools\legacy_export\import.py` |
| `tools/art/snes_convert.py` | The converter: takes any picture to the game's rules (15-bit colors, 5-step shading ramps, no partly transparent pixels), with an outline if asked; `--check` says whether a picture keeps the rules. Claude | `python tools\art\snes_convert.py in.png out.png --to 32x32 --outline` |
| `tools/art/blender_chimera_test.py` | Makes the Blender take of the CHIMERA Fighter for the art test: builds the model by script, renders it from above, converts it. Claude | `python tools\art\blender_chimera_test.py` |
| `tools/art/blender_ship.py` | Makes the CHIMERA's pictures by the Blender route: one model in three poses (Fighter, Guardian, Battloid), each with its banking frames, and the in-between frames of every change of form, into `tools\out\art\ship\`. `tools/art/ship_anim.py` then makes the moving pictures of them for the approval page (the forms banking, the change of form). Nothing is installed until you approve it on a page. Claude | `python tools\art\blender_ship.py` |
| `tools/art/blender_explosion.py` | Makes explosion animations by the Blender route: three takes at two sizes, as frames and as moving pictures for the approval page (`--install` puts the takes you chose into `assets\effects\`), into `tools\out\art\explosion\`. |
| `tools/art/blender_shots.py` | Makes the shots of the six guns, the two enemy shots and the bomb by the Blender route, with a moving picture of the ship firing each gun as the game does, into `tools\out\art\shots\`. |
| `tools/art/blender_enemies.py` | Makes the stage's enemies (each level and banked both ways), the boss's guns and bridge (whole and wrecked) and the shield item by the Blender route, with moving pictures for the approval page, into `tools\out\art\enemies\` (`--install` puts what you approved into `assets\`). |
| `tools/art/blender_side.py` | Makes the side-view pictures by the Blender route into `tools\out\art\side\`: the CHIMERA from the side in three forms (level, nose up and down, the changes of form, coming about), the seven planes from the side, the tank, flak gun, missile site and missile, and the HISTONE BUNKER's parts whole and wrecked (`--only ship`, `planes`, `ground` or `bunker` makes one group). |
| `tools/art/blender_pixel.py` | Makes side view's sprites in Blender from the pictures the owner picked, into `tools\out\art\pixel\`: each model is its picked picture made solid, pixel for pixel, so Blender can turn it (the drone nose up and down); the tank and the tower as they are. The ship has its own tool, `tools/art/blender_rig.py`. |
| `tools/art/blender_rig.py` | Makes the CHIMERA from the side as one Blender model that transforms, into `tools\out\art\rig\`: a chest, nose, head, backpack with wings and fins, two legs, two arms and the gun pod, posed as Fighter, Guardian and Battloid, with eight frames between each pair of forms, nose up and down, and coming about; three flat tones a color and a dark outline. |
| `tools/art/blender_weather.py` | Makes side view's weather by the Blender route into `tools\out\art\weather\`: three clouds that drift between the far backdrop and the ground, the dust a tank throws up behind it and the smoke over a wrecked part of a fortress (`--install` copies the frames into the game). |
| `tools/art/side_models.py` | Not run by itself: the models that exist only for side view (the Battloid standing, the tank, flak gun, missile site and missile, and the HISTONE BUNKER's parts whole and wrecked), which `tools/art/blender_side.py` renders. |
| `tools/art/boss_install.py` | Puts the boss's hull where the game loads it: a bought picture (`--take b_1` is your B2; `core_0` to `core_3` are the RD Core takes), taken to the game's rules, into `assets\placeholder\boss\` until you approve one. The hulls you paid for are kept in `tools\art\bought\boss_hull\` with their records. |
| `tools/art/hull_halves.py` | Cuts a boss hull into a stern half and a bow half and joins two halves back into one hull, because RD Pro draws at most 256 pixels a side. `--clean` removes stray specks; `--clear` empties a box (a painted engine wake the picture's edge cut off); `--taper` cuts the bow half back to the angle of the stern half's sides. Claude | `python toolsrt\hull_halves.py join stern.png bow.png hull.png` |
| `tools/art/blender_find.py` | Where Blender is on this PC (it is not on PATH). Claude | `python tools\art\blender_find.py` |
| `tools/art/rd.py` | Retro Diffusion, the only tool that can spend money. `balance` and `estimate` are free; `make` needs `--yes`, which Claude passes only after you have seen the cost and the balance on a page and agreed. `fetch` saves a job already paid for and `recent` lists the account's jobs, both free. Reads your key from the environment variable `RD_API_KEY`, which Claude fills from your key file for that one command | `python tools\art\rd.py balance` |
| `tools/review/build_art_takes.py` | Builds an approval page of art takes: each take alone and pasted into a screenshot at x1 and x4, and a font card. Claude publishes it and sends you the link | `python tools\review\build_art_takes.py tools\review\pages\phase-c-art.json` |
| `tools/audio/render.py` | The sound tool: turns a song file or a sound effect into an audio file under `tools\out\audio\`. `check` tests every sound data file against the rules. Claude | `python tools\audio\render.py song <song.json>`, `python tools\audio\render.py sfx shoot`, `python tools\audio\render.py check` |
| `tools/audio/compose.py` | Turns each song idea (a short Python file in `tools/audio/arrangements/`, one per song) into its song files in `data\audio\songs\`: the song and any versions. Refuses an instrument you have not approved. Claude | `python tools\audio\compose.py --all` |
| `tools/audio/styles.py` | What a song idea is, and the styles that play one: ambient, progressive, trance and techno (breakbeat, down-tempo and drum and bass are retired) (no command of its own). Claude | |
| `tools/review/build_mix_page.py` | Builds a mixing page: every track of each song with its own level, Mute and Solo, so you do the mix and give a verdict; you copy your answers back. Claude publishes it and sends you the link | `python tools\review\build_mix_page.py tools\review\pages\mix-take_i.json` |
| `tools/audio/install.py` | Puts the songs and effects you chose (`data/audio/chosen.json`) into `assets/audio/`, marks them approved, sets the loop flags; `--check` says if anything differs | `python tools\audio\install.py` |
| `tools/audio/measure.py` | Measures a song by numbers (levels every 8 bars, clipping, the loop's join) and says what is wrong, since Claude cannot hear it. Claude | `python tools\audio\measure.py --all` |
| `tools/audio/instruments.py` | The instruments the sound tool plays: the browser game's 27, and a second group made for the new songs (deep and rolling bass, rave stabs, a break kit); run it to list them. Claude | `python tools\audio\instruments.py` |
| `tools/audio/hifi.py` | The clean instruments for the new music: recordings of real drums, pianos and mallets from a public-domain library (downloaded once to `tools\out\vcsl\`) and undistorted synth basses, leads and pads. Run it to list them and whether you approved each; `--audition` writes the page on which you approve instruments; `--keep` copies the approved recordings into `tools\audio\samples\`. Claude | `python tools\audio\hifi.py` |
| `tools/audio/engine.py` | The sound tool's voice, echo, filter and compressor (no command of its own). Claude | |
| `tools/audio/legacy_capture.py` | Captures the browser game's own sound in a hidden Chrome, with no speakers involved, and measures the sound tool against it. Claude | `python tools\audio\legacy_capture.py`, then `python tools\audio\legacy_capture.py --compare` |
| `tools/review/build_audio_page.py` | Builds an approval page of sounds: renders each song and effect named in a description, then builds the page. A gun's sound can be played as a burst, the way the game plays it. Claude publishes it and sends you the link | `python tools\review\build_audio_page.py <description.json>` |

## Folders

| Folder | Holds |
|---|---|
| `legacy\` | The browser game, unchanged |
| `docs\` | The design, roadmap, decisions, rules, research |
| `assets\` | What the game loads: `audio\` (the sounds you chose), `font\` (the font you approved), `ships\` (the CHIMERA you approved, made by `tools/art/blender_ship.py --out assets/ships`) and `placeholder\` (the browser game's art, standing in until you approve or replace each picture) |
| `scenes\`, `scripts\`, `data\` | The Godot game. `scripts\sim\` is the play itself, with no drawing in it; `data\ship\`, `data\enemies\` and `data\stages\` are the numbers it plays by. `data\audio\` holds the songs and sound effects as note data, which the sound tool turns into audio |
| `test\` | Tests: `unit`, `integration`, `replays`, `bots` (Godot) and `tools` (Python) |
| `tools\` | The tools above; `tools\out\` is their output and is not in git |
| `export\`, `play\build\` | Builds; not in git. A build from `develop` writes a play journal into `play\build\journal\`, one file a run |
| `addons\gut\` | GUT 9.7.1, the test runner |

## What this PC needs

Godot 4.7.2 with its Windows export templates, Python 3 with numpy and Pillow, ffmpeg, Blender. All were
present on 2026-12-03. Capturing the browser game's sound and bringing its pictures across also use Chrome or Edge. A Retro Diffusion
take uses your key from `%USERPROFILE%\.config\retrodiffusion\api_key`, the file The Last Shogunate project made;
Claude hands it to the tool for one command and it is never kept in this folder.

## Branches

`main` is the browser game (tag `js-final`). `develop` is the Godot game; Claude pushes it when the full suite
passes. `develop` goes into `main` only when Matt says so.
