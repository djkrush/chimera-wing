# Chimera Wing: technical design

The technical plan of `docs/designs/chimera-wing-godot-foundations.md`, kept current as the code changes. Where
this file and the design differ, this file describes what is built and "Decisions made while building" says why.
Phases A to D are built: sections 3 to 5 and 9 to 11 are in code (Phase D, `docs/designs/phase-d.md` for the
formats); sections 6 to 8 are built as far as the Fighter, one gun and plane targets, and Phases E to G complete them.

Engineering structure is Claude's to decide and report under the first tenet. Where an alternative was
weighed, the Alternatives section says why it was not taken; the owner can overrule any of them.

## 1. Repository and branches

*   The browser game is finished first: `major-gameplay-improvement` is merged into `main`, both are pushed,
    and that point is tagged `js-final`.
*   `develop` is cut from `js-final`. On it the browser game moves into `legacy/` (`index.html`, `js/`, its
    `README.md`, `CLAUDE.md` and `FUTURE.md`), unchanged and still runnable by opening `legacy/index.html`.
    The Godot project sits at the repository root.
*   Claude commits to `develop` and pushes it when the full suite passes. `main` keeps the browser game until
    the owner says to move `develop` into it.

## 2. Hard numbers

| Setting | Value | Why |
|---|---|---|
| Engine | Godot 4.7, the patch version installed on the owner's PC, recorded in `CLAUDE.md` in Phase A | One toolchain on this PC |
| Renderer | Compatibility | The simplest renderer, and the one Android phones can run later |
| Screen | 256 x 224, square pixels, landscape only, whole-number scaling, nearest filtering, pixel snap | The SNES's own screen |
| Play tick | 60 per second, fixed | Every timing in the game counts ticks |
| Physics interpolation | Off | The game draws exactly what the tick computed |
| Colors | 15-bit; shading in 5-step ramps; no soft edges or gradients | The look the owner wants kept |
| Controls | D-pad, A, B, L, R, Start (table in section 6; Select until 2026-12-05) | Keeps a phone version possible |
| Test runner | GUT 9.7.1 | In use on The Last Shogunate |

## 3. Simulation and drawing are separate

```text
 keyboard / gamepad ──┐
 recorded input ──────┼─► one input record per tick ─► SIMULATION ─► ordered list of play events
 bot ─────────────────┘                                 │  ▲                 │
                                                        │  └ play random     ├─► replay check (compares text)
                                        state each tick │    source          ├─► journal file (adds the clock time)
                                                        ▼                    └─► drawing and sound
                                               DRAWING ◄── looks random source
```

*   **Simulation.** Plain GDScript objects with no scene nodes: the ship, enemies, bullets, targets, the stage
    script. It advances one tick at a time from one input record and nothing else. It never reads the keyboard,
    the clock, the screen or a file while stepping. Collisions are computed by the game's own code.
*   **Play events.** Each tick the simulation appends events to an ordered list: the tick number, a name,
    and fields that are whole numbers or ids. This list, written as text, is what a replay is checked against.
    It has no clock time and no build number in it. Every 60 ticks it includes a `state` line (the random
    source's state, the ship's position, the counts of live bullets and targets), so a change that moves
    nothing else still shows.
*   **Drawing.** Scenes and nodes that read the simulation's state after each tick, and its events for
    one-off effects and sounds, and draw them. Drawing never changes simulation state.
*   **The tick** runs in Godot's fixed physics step, 60 times a second. On a slow frame Godot runs the missed
    ticks before drawing; nothing is skipped.
*   **Pause** sits outside the simulation. While paused no tick runs and nothing is recorded.

## 4. Play space and modes

The simulation uses one space with three axes, measured in screen pixels: **across**, **up** and **forward**.
Positions and speeds are decimal numbers; every position written to a play event is rounded to the nearest
whole pixel, halves away from zero. A pair of numbers in a data file is always (across, forward) in top-down
and (forward, up) in side-view; a hit box pair is its half-width and half-height.

Each mode has two halves:

*   A **play rule set** beside the simulation: which axes the ship moves along, the field's bounds, how the
    stick maps to movement, which moves a bot may make.
*   A **projection** in the drawing layer: where a play-space position lands on screen.

| Mode | Ship moves along | Field (pixels) | Enemies come from | Drawn as |
|---|---|---|---|---|
| Top-down | across, forward | across 0 to 256, forward 0 to 224 | forward | across = screen x; forward = up the screen |
| Side-view | forward, up | forward 0 to 256, up 0 to 224 (ground at up = 24) | forward | forward = screen x, rightward; up = up the screen |

In side-view the ship cannot go below the ground line, and a bullet that reaches it ends there. What a stage
scrolls past (its ground targets and where they stand) is part of the stage's data; the drawn backdrop follows
the stage's scroll position and never sets it.

**What is shared by every mode:** the ship's state, targets and damage, the bullet and target pools, the
collision code, the stage script, the runner, the play events, the journal and the bots.

**What is per mode by design:** the play rule set and projection above, each gun's behavior (a block per
mode in the gun table), each form's role, and the enemy paths and firing patterns. One rule serving every mode
is an aim, to be shown mode by mode; the ring and behind-the-ship modes will test it, and their documents say
what in this section they change.

## 5. Repeatable play

*   **Random numbers.** The simulation draws from one seeded source: xorshift32 with shifts 13, 17 and 5, the
    state kept to 32 bits by masking after each left shift. Seed 1 gives 270369, 67634689, 2647435461. A
    seed of 0 is replaced by 1. A whole number below N is the next value modulo N; a chance of p is the next
    value below p times 2 to the power 32. The source is handed to the simulation when it is created; the
    simulation holds no reference to any other.
*   **Looks.** Shake, particles and the like draw from a second source that the simulation cannot reach.
*   **The bot** has a third source of its own.
*   **Input.** One record per tick: eight bits, in this order from the lowest: left, right, up, down, fire,
    special, transform, and one unused bit that is always zero. Pause is not in the record. Left and right
    held together cancel, as do up and down. The record before the first tick is all zeros.
*   **A recording** is a text file: the seed, the stage id, the starting ship state, the journal version, and
    one line per tick of input. Beside it sits the expected list of play events.
*   **Where recordings come from.** The recordings the tests depend on are made by the policy bot on fixed
    seeds, so re-making them after a deliberate rule change is one command. Recordings the owner flies are
    kept for looking at but are not part of the suite.
*   **The bot's seeds.** A stage's bot runs use seeds 1 to 20 for both the play source and the bot's own.
*   **Limit.** Results repeat with the same Godot program on this PC. A Godot upgrade is a commit of its own
    that contains only re-made recordings. Matching across machines of other kinds is not promised and is not
    needed until Android is.

## 6. The ship

*   **Hull.** The CHIMERA, the browser game's starting hull.
*   **Forms and their roles.** The owner's rule: the Fighter is strong but fires forward only; the Guardian
    spreads and attacks the ground but is much weaker per attack; the Battloid is very strong but only as
    direct focused fire on bosses. Balance is worked out in play so that each form has a role.

| Form | Top-down | Side-view |
|---|---|---|
| Fighter | Fast, small target, strong forward-only gun: for dodging and single targets ahead | Fast, strong forward-only gun: for air targets and getting past heavy fire |
| Guardian | A wide spread, much weaker per hit: for clearing groups | Fires forward and down at the ground, much weaker per hit: for turrets, tanks and base parts |
| Battloid | Slow, armored, very strong focused fire: for boss parts | Slow, armored, very strong focused fire: for boss parts |

*   **Guns.** The ship starts with the CHIMERA's own three from the browser game: twin cannon (Fighter),
    spread shot (Guardian) and laser (Battloid), and the owner's second for each (2026-12-04): vulcan (the gun pod was tried and dropped), helix
    wave and shotgun, so the hangar has a choice of two per form, all owned from the start. Every Guardian gun
    fires straight from the nose and on a diagonal from each arm. Until the hangar exists, the
    proving-ground list has a switch per form that picks which of the two a stage is flown with.
*   **Special.** One, refilled at takeoff: a bomb, two uses, that removes every enemy bullet, does 24 to
    every target on the field that can be hurt, and keeps the ship safe for 45 ticks (the owner, 2026-12-04).
*   **Hits.** The ship is not a target in the target list; enemy bullets and enemy bodies are tested against
    its hit shape. A hit costs one shield and gives a short spell of invulnerability; a hit at zero shields
    fails the mission.
*   **No armor** (the owner, 2026-12-05, F42): a hit costs a shield in every form. The Battloid's mending plate of
    Phase E (E3) is removed.
*   **A flight's loadout** is one gun per form, given to the simulation when it is built, named in
    `stage_start` and kept in the recording. The gun format is `docs/designs/phase-e.md` section 5.
*   **Controls.**

| Button | Action | Keyboard |
|---|---|---|
| D-pad | Move | Arrow keys |
| B (the bottom button of an SNES pad) | Fire (held down fires continuously) | Z |
| A (the right button) | Special | X |
| R | The next form: Fighter, Guardian, Battloid, then Fighter again | S (and C) |
| L | The form before: Fighter, Battloid, Guardian, then Fighter again | A |
| Start | Pause | Enter |
| (keyboard only, for testing) | Mark this moment in the journal; save a recording | F; F9 |

## 7. Targets and damage

Everything the player can hit (a plane, a turret on a boss, a ground gun) is a target: a position, a hit
shape, hit points and a single take-damage rule. A boss is a parent with child targets placed relative to it.
Homing shots, the special and blasts all ask the same list, and none of them can hurt a part that is still
protected.

*   **Pools.** Player bullets, enemy bullets and targets each have their own pool and cap, so enemy fire can
    never crowd out the player's shots. A full pool refuses a new item; the oldest is not removed. A boss's
    parts are counted before the boss arrives and always have room.
*   **Air and ground.** A top-down stage has no ground targets (the owner, 2026-12-04, replacing the design's
    ground-capable bullets: nothing there may be out of a form's reach). In side-view, position decides: any
    bullet that reaches a target hits it. A boss's parts can be hit by every gun in both modes.
*   **Stages that cannot be won are caught by a data check:** every part a boss part waits on exists and the
    waiting has no loop; every target in a stage can be hurt by a gun the ship carries in that mode.

## 8. Stages

A stage is a data file: a timeline of events in ticks (spawn this group on this path, start the boss, end when
this force is beaten). Enemy paths and firing patterns are named entries in shared data files. A boss mission's
stage is the fight toward the boss followed by the boss, in one mode. Formats are in the phase plans
(`docs/designs/phase-d.md`; bosses and their fire programs, `docs/designs/phase-f.md` sections 3 and 4).

## 9. The play journal

The journal is a file of JSON lines for reading after a playtest. It is fed from the list of play events; a
separate thread adds the clock time and writes the file, so a busy disk never holds up a tick. It is on in
builds from `develop` and off in builds from `main`. It is off in tests and bot runs, which read the event
list directly and write their results under `tools/out/`.

| Event | Fields |
|---|---|
| `start`, `quit` (journal only) | build stamp, journal version |
| `stage_start` | stage id, mode, seed, hull, the three guns, shields, the boss flown |
| `spawn` | enemy type, position |
| `state` (every 60 ticks) | the random source's state, the ship's position, live player bullets, enemy bullets and targets |
| `sum` (every 900 ticks) | ticks in each form, shots fired, kills, hits taken, most bullets on screen |
| `form` | form changed to |
| `special` | uses left |
| `hit` | what hit the ship (enemy type or bullet kind), form, shields left |
| `kill` | enemy type, gun or special that did it |
| `boss_start`, `boss_part`, `boss_end` | boss started; a part destroyed (which, by what); boss beaten, with ticks taken |
| `stage_end` | cleared or failed, ticks, hits taken, kills out of enemies spawned, score |
| `flag` (journal only) | the song, backdrop and stage ids when the owner presses F |

## 10. The bots

*   **Replay bot.** Feeds a recording's input to the simulation.
*   **Policy bot.** A simple player: it moves away from the nearest bullet that will reach it, lines up on the
    nearest target, keeps the fire button held down, changes form by a fixed rule from the role table, and uses
    the special when shields are at one. It reads only what a player could see.
*   **What its numbers are for:** whether a stage can be cleared, how long it takes, and how those change
    between builds. They are compared with each other, never read as what a person would score. Feel and
    readability are judged by the owner.

## 11. Tests

*   **Unit tests** for every simulation script.
*   **Replay tests.** Each stored recording reproduces its stored event list.
*   **Bot tests** (full suite only, with a 30-minute deadline of their own). On each stage the policy bot
    flies seeds 1 to 20. The test fails only at the extremes: the bot clears none of the 20, or it clears all
    20 with the ship's shields set to zero. Everything between is reported on the sign-off page (how many
    cleared, how long, how many hits) for the owner to read, because those numbers describe the bot as much as
    the stage.
*   **Budget test.** With 100 player bullets, 200 enemy bullets and 40 targets live, the simulation tick's
    median over five runs of 600 ticks is under 2 milliseconds, in the exported game on the owner's PC. It is
    run for a sign-off, not on every push; a skipped run does not count as a pass. If it fails, a first-pass
    sort by position is added to the collision code; not before.
*   **Checks on data.** Every id named in a data file exists; every screen text fits its box; every picture
    uses 15-bit colors with no partly transparent pixels; everything a stage loads is in the art registry.
*   **Commands.** A fast command that runs the tests touching changed files, and a full command. Both end in
    one result line. A failing test stops a push; it never holds up the owner's playtest.

## 12. Approval pages and sign-off

*   **Page builder.** A tool turns a short description (title, cards, each with pictures, audio or a table,
    and a choice) into one HTML page. A session publishes the page as a private artifact and gives the owner
    the link. He answers in chat; the session writes his choice, his words and the date into
    `docs/decisions.md`.
*   **Art registry.** One data file lists every picture and sound the game loads with its status,
    `placeholder` or `approved`. A sign-off build fails its check if the stage loads any placeholder.
*   **A mode's stage is ready for sign-off when:**
    1.  all three forms fly and fire in it, with both guns of each form selectable from the stage list;
    2.  it has an enemy for each enemy-bullet kind it uses;
    3.  it can be started with its simple boss and without;
    4.  the HUD, pause, defeat and clear all work (until briefings exist, defeat and clear return to the stage
        list);
    5.  every play event the stage can cause is written;
    6.  the replay, bot and budget tests pass;
    7.  everything it loads is `approved` in the registry, including the font, one song and its sound
        effects.
*   **A stage's plan is approved first.** Before a mode's stage is built, the owner sees its plan on a page:
    the enemy waves in order, the boss, and which ideas from which shooters it uses.
*   **Outcomes** are in CUJ 1. An approval is provisional until the mode has been played inside a real Earth
    mission.

## 13. Art and sound

*   **The art test (Phase C).** The CHIMERA Fighter, top-down, three ways on one page at sprite size and
    inside a screenshot: built in Blender from simple shapes by a script and rendered down; the browser game's
    existing sprite; and one Retro Diffusion take on RD Lite. The page states the Retro Diffusion cost and
    balance before anything is spent. The owner's pick sets the route for ships and enemies: **Blender**
    (2026-12-04; the Retro Diffusion take was not made).
*   **Effects** (explosions, shots, shield and special effects) are made in Blender whatever the route.
*   **Backdrops** (starfield, banded sky, scrolling ground) are drawn by the game.
*   **The converter** (`tools/art/snes_convert.py`) takes any picture to the game's rules: reduced by whole
    blocks, any pixel under half transparent removed and the rest made solid, colors reduced to 15-bit, shades
    snapped to the nearest step of a 5-step ramp built from the picture's own main colors (four ramps unless
    told otherwise, six at most), and an outline on request. Its check faults any picture that is not 15-bit or
    not solid-or-absent; a test runs it on every PNG under `assets/`. The rule in full:
    `docs/designs/phase-c.md` section 3.
*   **Starting art.** `python tools/legacy_export/import.py` opens the browser game in a hidden browser and
    writes its finished pictures into `assets/placeholder/`: the CHIMERA (three forms from above with banking
    frames, and from the side) and Earth's enemies (fighter, bomber, methyl, gunship, sniper, heavy, sam) from
    above and from the side, each registered as `placeholder`. Shots, explosions, engine flames and bosses are
    drawn by the browser game as it runs and cannot be written out; they are made new. The font is a table of
    dots, not a picture: the export draws its 54 characters onto a sheet (layout in
    `data/art/font.json`). The owner approved it on 2026-12-04: it is `assets/font/font.png`, the game's font.
*   **A picture's place says its status.** Placeholders live under `assets/placeholder/`; an approved picture is
    installed outside it. A test holds the registry to that.
*   **Sound.** An offline tool (`tools/audio/`) turns song and effect data into audio files. Its target is the
    browser game's sound: the same instruments, and voices that can slide, bend, waver and swell as they do
    there, through the same echo. What it reproduces, and the data formats, are in `docs/designs/phase-b.md`;
    measured against a capture of the browser game it matches sample for sample (section 16, Phase B). Looping songs loop from their start;
    short pieces such as the clear and fail jingles play once. Any limit on voices is a new rule for the Acen
    skill to follow, not something the browser game has. The Acen skill writes new songs in that style (1992
    breakbeat hardcore tempo and harmony, original melodies) and builds a page of takes for the owner to
    choose from.

## 14. Documents

| File | Holds |
|---|---|
| `CLAUDE.md` | The first tenet in full, hard numbers, how we work, commands, layout, architecture rules. Under 200 lines. |
| `docs/process.md` | Detail behind the rules: the journal, sign-off, approval pages, tests, re-making recordings. |
| `docs/roadmap.md` | "Now" and "Open", the phase table, and every idea from `FUTURE.md` and the playtest notes with where it stands. |
| `docs/decisions.md` | The owner's decisions with his words and dates. |
| `docs/rules.md` | Standing design rules, one line each. |
| `docs/tech-design.md` | This file: the technical plan, kept current as the code changes. |
| `docs/GDD.md` | The game: missions, forms and roles, the story outline. |
| `docs/research/shooters.md` | What earlier sessions learned from other shooters, carried over from `FUTURE.md` so it is not buried in `legacy/`: the list of sources (GameFAQs guides for U.N. Squadron, Carrier Air Wing, Gradius III, Axelay, Thunder Force IV, Radiant Silvergun, R-Type III, Darius Twin and Strikers 1945 II; the source code of two 1942 remakes and three small open-source shooters; reviews of six more) and the idea catalog, each idea with the game it comes from and whether the owner kept or dropped it. New sections are researched and added for 1943, Gyruss and Afterburner, which the catalog does not cover, before the mode that draws on each is designed. |
| `docs/art-audio.md` | The owner's standing art and sound direction: Robotech for ships and portraits, Truxton for mechanical detail, Space Battleship Yamato and Star Destroyers for capital ships, ground fortresses for side-view bosses, machines only; the Acen-derived music style; SNES limits. |
| `CHANGELOG.md`, `README.md` | What changed; the owner's map of tools and shortcuts. |

## 15. What exists today (Phases A to F, in progress)

| Path | What it is |
|---|---|
| `project.godot`, `export_presets.cfg` | The project at the hard numbers; one export preset, "Windows", the data pack inside the program |
| `scenes/main.tscn`, `scripts/run/main.gd` | The boot scene: starts `fixture_min` or the stage after `--stage`; `--bot` lets the policy bot fly; `--capture <ticks>` saves a frame and quits |
| `scripts/sim/` | The simulation, no nodes: `simulation.gd` (the tick), `sim_rng`, `sim_input`, `sim_events`, `sim_pool`, `sim_bullet`, `sim_target`, `sim_ship`, `sim_collide`, `sim_path`, `sim_pattern`, `sim_stage`, `sim_data`, `sim_boss`, `sim_pickup`, `modes/sim_mode` (the rule set a flight asks), `modes/top_down`, `modes/side_view` |
| `scripts/logic/` | `data_loader.gd` (data files to dictionaries), `recording.gd` (a recording as text), `asset_map.gd` (which file an id means) |
| `scripts/bot/` | `replay_bot.gd`, `policy_bot.gd` |
| `scripts/input/input_reader.gd`, `scripts/autoload/input_setup.gd` | The keyboard and pad as one input byte; the actions |
| `scripts/autoload/settings.gd`, `play_journal.gd` | Where output goes and whether the journal is on; the journal and its writing thread |
| `scripts/run/stage_runner.gd`, `scenes/stage/stage.tscn` | One stage: steps the simulation each physics tick, records the input, feeds drawing, sound and journal; pause; F and F9 |
| `scripts/view/` | `stage_view.gd` (draws the state), `hud.gd`, `bitmap_text.gd` (text from the font sheet), `sound_player.gd` |
| `data/ship/`, `data/enemies/`, `data/stages/`, `data/art/asset_map.json` | The three forms, their guns; three enemies (a plane, a ground gun, a heavy), four paths, one pattern; the stages `fixture_min` and `fixture_ship`; the asset table |
| `tools/bot_run.gd`, `tools/make_replays.py`, `test/replays/` | A bot flight with no window; the command that re-makes the stored recordings; the recordings of both proving stages on seeds 1 to 3 with their event lists |
| `test/unit/sim/`, `test/integration/`, `test/bots/` | A test file per simulation script; runs with the drawing attached; the bot on seeds 1 to 20 |
| `addons/gut/` | GUT 9.7.1, unchanged from its GitHub release |
| `data/play/journal_version.json` | The journal's version, in one place |
| `scripts/sim/sim_boss.gd`, `data/bosses/bosses.json`, `data/stages/fixture_boss.json` | Bosses: the parent, its parts and their fire programs; the test boss; its proving stage |
| `scripts/view/stage_list.gd`, `scripts/view/hud.gd` | The stage list (stage, boss on or off, guns); the HUD's two rows and the PAUSE, FAILED and CLEAR panels |
| `scripts/run/budget.gd`, `tools/budget.py` | The budget test in the game, and the tool that runs it in the exported build |
| `tools/capture.py` | Frame capture |
| `tools/journal/read.py`, `tools/review/build_report.py`, `.claude/skills/playtest-report/SKILL.md` | The journal reader, the playtest report page and its skill |
| `tools/review/build_signoff.py` | The sign-off page of a mode's stage |
| `data/art/registry.json` | The art registry: the chosen sounds (approved) and the starting art (placeholder) |
| `test/unit/` | `test_pack_settings.gd` (the hard numbers by key), `test_suite_health.gd` (every test script parses) |
| `test/tools/` | Python `unittest` files for the tools |
| `tools/godot.sh`, `tools/godot.cmd`, `tools/godot_path.py` | Find and run Godot (shell, Windows, Python) |
| `tools/test_fast.py`, `tools/test.sh`, `tools/test.cmd` | The test command |
| `tools/build_stamp.py`, `tools/export_build.py` | The build stamp and the Windows build |
| `tools/review/build_page.py`, `tools/review/page.html` | The approval-page builder and its template |
| `tools/art/registry.py` | Lists the art registry |
| `tools/audio/instruments.py` | The sound tool's bank: 27 instruments synthesized at 32 kHz and passed through BRR, from one seeded source |
| `tools/audio/engine.py` | The voice (pitch, envelope), panning, the echo, the low-pass, the compressor, and the seamless-loop chain |
| `tools/audio/render.py` | The song and effect formats, their rules, rendering, and WAV and Ogg writing |
| `tools/audio/hifi.py`, `tools/audio/samples/` | The clean instruments for new music (recordings and undistorted synthesis), the owner's approved list, the kept recordings, and the instrument audition page |
| `tools/audio/compose.py`, `tools/audio/arrangements/` | The vocabulary for writing a song, the command that writes song files, and one file per song idea |
| `tools/audio/styles.py` | A song idea (`Idea`) and the five styles that play one: breakbeat, downtempo, ambient, progressive, dnb |
| `tools/audio/measure.py` | A song measured by numbers: levels by band every 8 bars, and what is wrong |
| `tools/review/build_mix_page.py`, `tools/review/mix.html` | The mixing page: a level, Mute and Solo for every track of each song, and a verdict |
| `.claude/skills/acen-songs/SKILL.md`, `.claude/skills/song-versions/SKILL.md`, `docs/research/acen-study.md` | How to write a new song idea, how to make versions of one and add a style, and the study they rest on |
| `tools/audio/legacy_capture.py` | The browser game's sound captured in headless Chrome, and the comparison |
| `tools/review/build_audio_page.py`, `tools/review/pages/` | Approval pages of sounds, and the descriptions of the pages sent |
| `data/audio/sfx.json`, `data/audio/songs/` | The sound effects and songs as data |
| `test/tools/test_audio_*.py`, `test/tools/fixtures/audio/` | The sound tool's tests; the fixed short song; the browser game's seven songs as data |
| `tools/art/snes_convert.py` | The converter (15-bit, 5-step ramps, solid or absent, outline) and its check |
| `tools/legacy_export/import.py`, `tools/legacy_export/export.js` | Bring the browser game's pictures, font and a screenshot across with a hidden browser |
| `assets/placeholder/`, `assets/font/font.png`, `data/art/font.json` | The starting art: 46 sprites, all placeholders; the approved font sheet and its layout |
| `tools/art/blender_find.py`, `tools/art/blender_chimera_test.py` | Where Blender is; the Blender take of the CHIMERA Fighter |
| `tools/art/rd.py` | Retro Diffusion: balance, estimate, and (only with `--yes`) a paid take |
| `tools/review/build_art_takes.py` | An approval page of art takes, each alone and in a screenshot, and a font card |
| `test/unit/test_art_assets.gd`, `test/tools/test_art_assets.py` | Every registered picture loads in Godot and keeps the pixel rules |
| `legacy/` | The browser game, unchanged, hidden from Godot by `.gdignore` |

## 16. Decisions made while building

Engineering calls made where the design was silent or wrong. Newest phase last.

### Phase A (2026-12-03)

| # | Decision | Why |
|---|---|---|
| A1 | `.gitignore` ignores `export/*`, `play/build/*` and `tools/out/*` with `!<folder>/.gdignore`, not the folders themselves | The design lists `export/` and `play/build/` as ignored and also asks for a `.gdignore` in each; ignoring a folder outright would leave its `.gdignore` out of git, and a fresh clone would let Godot import builds |
| A2 | The review reports are in `docs/designs/review-2026-12/` | The design names that folder in the Phase A table and `review-2026-12-02/` under Additional Resources; the table and the session prompt agree |
| A3 | `tools/godot_path.py` added (not in the file table) | `test_fast.py` and `export_build.py` both need to find Godot and its version; one finder in the same order as `tools/godot.sh` |
| A4 | `test_fast.py` with no arguments runs every folder but `test/bots`; `test/replays` is a GUT folder beside `test/unit` and `test/integration` | The design gives `--changed` and `--full` only; a plain run is the natural "everything quick". Phase D's notes put replay tests in `test/replays` |
| A5 | `--changed` compares with `origin/develop` and adds to the design's mapping: `data/` also runs `test/tools`; `README.md` and `CLAUDE.md` run `test/tools`; a changed test folder runs itself; `docs/`, `legacy/`, `CHANGELOG.md` run nothing; any path not in the map runs everything but the bots | `origin/develop` is "what is not yet pushed", which is what the push rule guards. The registry and stamp tests read `data/`; the readme test reads the two documents; an unknown file is safer over-tested |
| A6 | One test run at a time in a checkout (an OS file lock); a Windows job object ends every child with the runner; the project is imported first when a script, scene or asset is newer than the last import | The Last Shogunate learned each of these the hard way; they are cheap now |
| A7 | A GUT run that reports no tests, or exits non-zero with no failure counted, is a FAIL | A parse error in GUT's own start-up prints no summary; silence must never read as a pass |
| A8 | `test_suite_health.gd` loads each test script with `load()` and asserts `can_instantiate()` | Re-loading the running script with the cache ignored breaks the GDScript VM in 4.7.2 (an internal error at the cast). Proven: a deliberately broken test file fails the suite |
| A9 | The art registry is `{ "version": 1, "assets": { "<path>": { "status", "note" } } }`, keyed by the file's path from the repository root | The design fixes the two statuses and leaves the shape open; a path key needs no id-to-file rule until Phase D adds one |
| A10 | The build stamp also has `dirty` (uncommitted changes) and its data hash is 16 hex digits of SHA-256 over path and bytes with line ends as LF | A playtest report must be able to say a build did not come from a clean commit; the hash must not change with a Windows checkout's line ends |
| A11 | `export_build.py --check` starts the build with `--quit-after 120` and reports whether it quit cleanly; the copy to `play/build/` leaves other files there in place | "A build that starts" is an exit check and should be one command. From Phase D the journal is written beside the build, and a new build must not delete it |
| A12 | An approval page's cards carry radio buttons and a notes box, and the page gathers the picks into one text box with a Copy button; pictures and sounds are inlined as data URIs | The owner answers in chat (design section 12); this gives him one thing to paste. An artifact page can load nothing from disk, so the page has to be self-contained |
| A13 | `project.godot` also sets a black default clear color and the `4.7` feature tag; `test_pack_settings.gd` also asserts the main scene, the texture import defaults, GUT's plugin and the three autoloads | "A blank screen" should be black, not Godot's grey; the extra assertions are the rest of the design's `project.godot` row |
| A14 | `play.cmd <stage id>` passes `-- --stage <id>` to the game | The design fixes the command, not how the id arrives; user arguments after `--` are Godot's own way. Phase D reads it |
| A15 | Two tool tests beyond the table: `test_build_stamp.py`, `test_test_fast.py` | The design's coverage rule: every tool the owner runs has a tool test |

### Phase B (2026-12-03)

The plan is `docs/designs/phase-b.md`; its section 3 lists what in the design's starting notes the code proved wrong.

| # | Decision | Why |
|---|---|---|
| B1 | The tool renders at 48 kHz with straight-line interpolation of the 32 kHz samples, not at 32 kHz with the SNES's Gaussian filter | The target is the browser game's sound as the owner heard it, and that is what the browser did. `audio.js` calls itself S-DSP-like in its header; its code is not |
| B2 | The browser's own behaviour is copied where it is audible or measurable: pitch worked out once per 128 samples; a rate of 1 until a note's first block boundary; a glide re-anchored to that boundary; notes starting between samples; the echo's feedback one block late; the low-pass node's Q in decibels; Chrome's compressor | Each was found by measuring against a capture, not assumed. Without them the match was 0.95 to 0.99; with them 1.0000 for every instrument and effect and 0.999 for songs |
| B3 | The compressor's 6 ms look-ahead delay is taken back out of every file | In the browser every sound was 6 ms late; in the game an effect should start on its first sample |
| B4 | Each effect and song is rendered alone, through the full chain, with no per-file normalizing. Effects are rendered through one echo, the mission song's | Godot mixes files; the browser's shared compressor only ducked by a fraction of a decibel. Keeping the chain's own levels keeps the browser game's balance between effects and music. An effect was only ever heard through the current song's echo, and in play that was the mission's |
| B5 | A looping song is one file: what runs past the end is folded into the start, and the echo, filter and compressor are run over two passes with the second kept | That is what the browser's loop sounds like from the second pass on, and the file's last sample leads into its first with no crossfade |
| B6 | The tool has its own xorshift32 source (seed 1992). The bank is always built whole, in the browser's order. An effect with a random pitch is rendered as numbered variants from a seed made from its name | A render repeats; and with the same source put into the browser, the two banks can be compared sample by sample. The game picks a variant with its looks source (Phase D) |
| B7 | A song file is what `arrange` leaves: tempo, loop flag, echo, and tracks of options and note tokens, the tokens as a list of strings (a bar a line by convention). Sources are in `data/audio/` | The design's starting note, confirmed by the code. The page that captures the browser game writes its seven songs out in this form, so none was retyped. `data/audio/songs/` is two folders deep, so the export preset's filter leaves song sources out of the game; `sfx.json` is packed and is small |
| B8 | Songs are Ogg Vorbis and effects are 16-bit WAV, both at 48 kHz; an effect is mono when its two sides are the same. Long takes on a page are MP3 | Godot's usual pairing. The Ogg is written with ffmpeg's bit-exact flags so the same samples give the same file. Safari does not play Ogg, and the owner may open a page on a phone |
| B9 | The browser game's sound is captured by serving `legacy/js/audio.js` unchanged to headless Chrome, with the page's sound output replaced by an offline one and `Math.random` by the seeded source | No speakers, no microphone, the same result every run, and nothing under `legacy/` is edited. It is a tool, not a test: the suite must not need a browser |
| B10 | No limit on the number of voices in a song | The design leaves any limit as a new rule; the browser game had none (its mission song sounds dozens at once), and the files are rendered offline, so a limit would buy nothing but a thinner sound. If the owner wants a stricter SNES sound it becomes a rule in the Acen skill |
| B11 | Three modules (`instruments.py`, `engine.py`, `render.py`) in place of the design's two; the page tool is `build_audio_page.py`, not `build_songs.py`; the tests are five files, not one | The bank, the chain and the formats change for different reasons; the page tool serves effects as well as songs |
| B12 | Only numpy: the filters and the BRR encoder are plain Python loops, and the bank is cached under `tools/out/audio/` by a hash of `instruments.py` | No new dependency on the owner's PC. The whole bank builds in under two seconds, so the cache is a convenience; the exit-check test builds it afresh in two processes |
| B13 | A second group of ten instruments (`subdeep`, `bassroll`, `stabmaj`, `stabmin`, `pianobright` and the break kit `kit2`) built after the first 27 from a random source of its own | The owner judged the old songs not good enough and asked for the skill to learn from five reference songs; measured, their bass is 6 to 11 dB above the rest and of kinds the old bank cannot make, and their drums have grit and dynamics. A separate source keeps the first 27 identical to the browser game's, which the comparison still proves |
| B14 | Three additions to the song format, all off by default: a note's loudness as a third token field (`H:1:55`), `swing` for the song, `drive` (soft saturation of a track's own bus) | Dynamics on the hats and ghost notes, a little shuffle, and grit on drums and bass are what the study found missing. With none of them set a song renders exactly as before |
| B15 | A song is written as an arrangement, `tools/audio/arrangements/<id>.py`, and `tools/audio/compose.py` writes the song file from it; a test fails if the two disagree | A two-and-a-half-minute song is 13 tracks of 64 bars. The song file stays the flattened form the design asks for and the only thing the renderer reads; the arrangement is how a session can write and change one without errors |
| B16 | The study of the reference songs is done by program (`docs/research/acen-study.md` says how and how far to trust it) and takes only how the five songs are built. No audio is sampled and no line is copied; new songs are in other keys | Claude cannot hear, so measurement is the honest way to study them; and the game's music must be its own |
| B17 | New music has its own instruments and output chain (`tools/audio/hifi.py`, `"chain": "clean"`): 48 kHz samples with no BRR, recordings from VCSL (CC0) for drums, pianos and mallets, clean synthesis for the rest, a hall reverb by convolution with a seeded impulse response, no compressor, and a whole-song turn-down in place of clipping | The owner: the bass and kick were distorted, the drums poor, and "I am not trying to reproduce the sound quality of the original game". The first chain's compressor works on a 3 ms attack, which bends a 40 Hz bass; the second group's `tanh` drive did the rest. The first bank and chain stay for the effects he accepted, untouched (a test and the browser comparison prove it) |
| B18 | Ducking is a curve made from the kick's note times, not a compressor keyed by the kick's sound | Exact, repeatable, free of pumping artefacts, and it wraps round a loop's join |
| B19 | Candidate recordings are downloaded on first use into `tools/out/vcsl/` and are not in git. The recordings of approved instruments (and of the four waiting for his ear) are kept in `tools/audio/samples/` by `python tools/audio/hifi.py --keep`: mono, 48 kHz, 16-bit FLAC, only the 3.1 seconds an instrument can use, 3.3 MB for 35 files in place of 52 MB | A render and the tests need no network; the history does not carry what he turned down. Only the audition page, which also plays the rejected candidates, still needs the cache, and its one test skips without it |
| B20 | The Last Shogunate was read for its method only (which library its recordings came from, layering a recording with a synthesized body, a reverb, ducking); `hifi.py` and the chain are new code | The owner's standing decision (design, alternative 26) that its files are guides, and his pointer to it for how it found quality instruments |
| B21 | A song is an idea played by a style (`tools/audio/styles.py`). The idea is about twenty lines: home note, chords, a breakdown turn, a four-bar tune and its answer, a two-bar bass shape, a chord rhythm, a two-bar break, four instrument choices. The style holds form, layering, instruments and balance. Five styles: breakbeat (the game's main one), downtempo, ambient, progressive, dnb | His two requests of 2026-12-03 are one mechanism: a new song on the spot is a new idea; a version is the same idea in another style. One feel through the game comes from the styles being shared, not from songs being alike |
| B22 | The approved instruments are a list in code (`hifi.APPROVED`); `compose.Arrangement.build` refuses any other instrument, the first bank and the riser included, and a test holds the list to `docs/decisions.md` | "I need to approve the instruments that are used" is then a rule a mistake cannot break |
| B23 | An arrangement file may return several songs (`songs()`): the first is named as the file, the rest `<file>_<style>`. `compose.stale` also reports a song file no arrangement makes | A version must never drift from its idea; a deleted take must not leave its song file behind |
| B24 | Variation inside a style (which fill, which percussion pattern, which slow or fast beat) is chosen by a hash of the idea's id, not by a random source | The same idea always gives the same song, and two ideas in one style still differ beyond their notes |
| B25 | `tools/audio/measure.py` states the numeric checks as a tool: turned down to avoid clipping, too quiet, a loop that does not meet, a low end under the low-mid in a full section, and 8 bars (16 above 150 BPM) that measure the same as those before. A test runs it on every breakbeat song in the repository | The checks were prose in the skill; whoever writes a song cannot hear it, so they must be impossible to skip |
| B26 | In ambient and dnb a chord lasts two bars and the tune is stretched to half speed; a note that would cross the bar line stops at it | A tune keeps its sung pace at 172 BPM and gains room at 71; song files stay one bar a line |
| B27 | Left in the tool though no new song may use them: the second instrument group of section 10 of the phase plan (`subdeep`, `bassroll`, the `kit2` drums and the rest), track `drive`, and the six turned-down clean instruments | The instrument page's description still plays the turned-down candidates, and the first two are covered by tests of the legacy path. Removing them is listed in `docs/roadmap.md` for the end of Phase B, once songs are chosen |
| B28 | A kit track may have `pitch` (semitones, -12 to 12): its drums are played that much slower and lower, and last longer in proportion. The breakbeat style uses -5 until the owner chooses | His description of the training tracks' drums: a break recorded fast and played slow. Resampling the approved recordings is that process itself, so no new drum recordings are needed |
| B29 | Sounds on trial (`hifi.WAITING`) may be used in the takes of the page that offers them, and nowhere else; `compose.py` allows approved and waiting instruments, and the installer will allow only approved ones | He judged `piano_fm` differently alone and in a song. Hearing a candidate inside a take is the better test, and the page says which sounds are unapproved |
| B30 | A style's drums are one job a track (kick; snare; hat; shaker; conga; clap), with no fills, rolls or ghost notes; a section ends with the kick and snare stopping for half a bar. An idea's `beat` is a kick lane and a snare lane only, four kicks and three snares a bar at most. Tests hold all of this | His rule that each drum track is minimal and the depth comes from the tracks together, and that the drums sound like a dance record, not a drummer |
| B31 | A sixth style, `trance` (128 BPM): steady kick, hat between the kicks, three bass notes after every kick, plucked chords on the idea's rhythm, sweeping chords ducked by the kick (`duck` on a chord track), a 16-bar bridge | He asked for it by naming artists; the style is built from the genre's common traits and takes nothing from their recordings |
| B32 | Five whole kits built by The Last Shogunate's method in new code (`hifi.KIT_PARTS`, `kit_boom`, `kit_dust`, `kit_house`, `kit_techno`, `kit_dnb`): a synthesized sweep under or in place of a recording, claps and hats shaped from band-limited noise, a light `tanh` saturation over the layers. They are the first sounds in the clean path with any saturation | The owner said those kits were very good and that recorded drums alone sound like a live drummer. The saturation is part of that sound; it is light, stated on the page, and his to refuse |
| B33 | A seventh style, `techno` (130 BPM), built from measurements of 14 tracks in the owner's folders (tempo, where the low end and the hats sit in the bar, where the bridge falls), not from any one track. Its repeating figure is made of the idea's own tune notes | He named artists and folders; measuring many tracks gives the style's traits without copying a song. The measuring script was a scratch file, like the first study's |
| B34 | Superseded the same day: only the break kit of B32 was approved, so whole kits are gone and kits are again `kit_<kick>_<snare>` (now also `dnb` kicks and `dnb`, `snip`, `click` snares) with every hat a letter of its own |  |
| B35 | A mixing page (`tools/review/build_mix_page.py`, `tools/review/mix.html`): `render.render_stems` renders each track through the clean chain alone, under the whole song's ducking, and the stems add up to the song to rounding error. Stems are mono 32 kHz MP3 files beside the page, loaded when a song is opened; the page places each at its pan. One page an idea | He does the mix because Claude cannot hear. Nineteen stereo tracks decoded at 48 kHz would need about 700 MB of memory in the browser; mono at 32 kHz needs a third of that, and levels, not width, are what the page is for |
| B36 | A track has a `name` (its function's name) and an idea a `mix` (`{style: {track name: multiplier}}`), applied by `compose.Arrangement`; a name that matches no track is an error | His slider values are data on the idea, so a re-render keeps his mix and a version can have its own |
| B37 | `Arrangement.only(bars, names)`: in the first four bars and the last, only kick, sub and bass play, in every style with drums | A looping file's start carries the echo and reverb of its end; with only undelayed low instruments in the last bar, what wraps round is clean. It also gives his opening: kick and bass, then hats and snare |
| B38 | Two drum rhythms on two kits in `breakbeat` and `dnb` only (first alone, second blends in, bridge, second alone, both, the loop ends on the first); the second pattern comes from a small bank by the idea's id. Changed by B41 | His experiment, and his rule that it is not for songs with the kick on every beat |
| B39 | `Idea.trick` switches on the piano trick in any style: `add_piano` walks the tune, then `harmonised` puts the two nearest chord notes under every tune note; in `breakbeat` the last eight bars are moved up two semitones (`moved`, `LIFT`) | His description of the device, his rule that chords complement a melody, and that it is not for every song |
| B40 | The tight snares are sized by measurement: across 18 of his progressive and techno reference tracks the backbeat sound falls 10 dB in 30 to 130 ms (median 46 in progressive) and sits between 800 Hz and 3.2 kHz; half the techno tracks have none | "Listen to the reference music to get an idea of the snare length and range" |
| B41 | The second rhythm is chosen to line up (`styles.second_rhythm`, `flams`): the bank `RHYTHM_TWO` has no snare on beats 2 and 4 (the first rhythm's place) and every hit on an eighth note; of the bank, the idea gets the first pattern, starting from one picked by its id, with no kick or snare a sixteenth away from the same drum of its first rhythm. Its hat plays in pairs. It is as loud as the first. A test holds all of it for every idea | He heard the two rhythms as out of time in drum and bass and as a quiet copy elsewhere. Measured, every kit's hits start within 1 ms of the step, so the fault was the patterns: the old bank put a second kick a sixteenth (94 ms at 160 BPM) from the first, and the same backbeat under it |
| B42 | `breakbeat` and `dnb` open on kick, sub and moving bass with the bass line whole, four bars, and end on the same four bars (a section `out`, `styles.LOOP`); the beat is whole from bar 5. `breakbeat` stays 64 bars; `dnb` is 88 (its 16-bar start became 8). The other styles keep their opening | "The end of the song is what the intro should sound like with the bass already in full swing. End each song with the same loop that the song uses in the start." The styles he marked Candidate were not changed, so that what he approved is what is kept |
| B43 | An idea names instruments by part for all styles or for one (`sounds={"answer": "grand", "dnb/melody": "grand"}`): `answer` is the line the bells played, `figure` the repeating notes. A track that is not on the style's usual instrument is named for what it is (`answer_piano`). Down-tempo and ambient take their tune's instrument only from a `"<style>/melody"` key | "since every song uses the same instruments they all sound very similar. I recommend trying the piano instead of the bells and even using multiple piano tracks". Per-style keys let a rework change while the same idea's candidates stay exactly as he heard them |
| B44 | `styles.USUAL`: a new song's air starts at 30%, a tune not on the piano at 70%, techno's hats at 140% (`Arrangement.usual`, under the idea's `mix`). Songs he already mixed carry an explicit 1.0 where he left such a track alone | Read from his 24 mixes, where he made those three moves almost every time; starting there saves him repeating them. It is Claude's reading of his numbers, recorded as such in `docs/decisions.md` |
| B45 | `versions(idea, styles)` gives exactly the styles named (all seven when none), and an arrangement file need not give the breakbeat song | Scrapped songs are deleted, and two ideas lost their breakbeat song |
| B46 | `styles.RETIRED`: breakbeat, down-tempo and drum and bass are made only when named; `versions(idea)` gives ambient, progressive, trance, techno. Their code stays until the clean-up (take G's down-tempo is a candidate and needs its style) | He stopped breakbeat and down-tempo after two rounds; drum and bass had no candidate either. B38, B41 and B42 describe retired styles |
| B47 | `data/audio/chosen.json` is the list of sounds he chose and what each is for; `tools/audio/install.py` renders exactly that list into `assets/audio/`, removes any other sound there, writes the registry entries, and `--check` (a test) fails when the three disagree. A song is `assets/audio/music/<song id>.ogg`; which stage plays which is the manifest's `use` text until Phase D's stage data names songs | One file to edit when he chooses, and nothing in the game that he did not choose |
| B48 | A looping song's flag is set in Godot's own import file: the tool has Godot import, changes `loop=false` to `loop=true` in `<file>.ogg.import`, and has Godot import again; a GUT test loads every registered sound and checks the flag against the song file | Godot writes the import file (its uid and paths); writing one by hand would break on an upgrade |
| B49 | A song with a sound still on trial (`hifi.WAITING`: air, the choir) may be installed when he chose that song on a mixer page | He picked Progressive B and Trance E as he heard and mixed them, air and choir included; refusing them would overrule his choice. He is asked about the two sounds for new songs |
| B50 | `styles.jingles(idea)`: a stage's start, clear and fail one-shots made from its song's idea (first bar of the tune; the answer over the bridge's chords and the home chord in the major; a falling line), so they are in the song's key by construction | The plan called for jingles in the chosen songs' keys; making them from the idea keeps key and tune tied to the song if it changes |
| B51 | The main menu song is `tools/audio/arrangements/title.py`: the browser game's title, its notes copied bar for bar into the file and played on approved instruments (its timpani and orchestra hit dropped: no approved instrument), plus the theme as an idea for the styles | He asked for a port or a remix of the old title. The notes are the project's own earlier work |
| B52 | An installed looping song is two passes in one file: the first from silence, then the seamless loop, with Godot's `loop_offset` at the join (`render.render_intro_loop`; the tool writes `loop=true` and `loop_offset` into the import file). Supersedes B48's flag-only step | A seamless loop begins with the echo and reverb of its own end, so played from its first sample it starts with a click and with the ending's tail: "it starts with a clip. It needs to start smooth and loop smooth". The file is twice as long; five songs are 18 MB |
| B53 | A mixing page's tracks are each the loop with a quarter second of its other end on both sides, after a pilot click encoded the same way; the page finds the click and loops from there, and fades in over 30 ms on play | Measured in Chrome: MP3 decoding put 34.5 ms of silence before every track, so every mixer page had a gap at the loop. The pilot makes the page right whatever a browser's decoder does |
| B54 | The jingles are the browser game's songs `stage`, `victory` and `gameover` as data in `data/audio/legacy/`, installed through a `legacy` entry of `chosen.json` in the old sound chain; `styles.jingles` (B50) is removed | He chose the originals over new ones; like the effects, they keep the browser game's sound |
| B55 | The menu song `title` is the old title's bars in a 32-bar form (`FORM`), its offbeat piano riff moved a sixteenth earlier and its echo exactly one sixteenth. Supersedes B51's bar-for-bar port | With no drums, a riff written between the beats was heard as the piano being "off by half a beat"; and an echo of one and a half sixteenths repeats notes off the grid |

### Phase C (2026-12-03)

| # | Decision | Why |
|---|---|---|
| C1 | The starting art comes across by one command that runs a hidden browser (`tools/legacy_export/import.py`), not through the session's browser tools or the owner | Any session can re-run it and it leaves no step for him; Phase B's capture already worked this way |
| C2 | The export page is `legacy/index.html` with two scripts added in memory; `legacy/` is never edited. `Math.random` is the play xorshift32 with seed 1 and the game's frame loop is stopped, so the screenshot (tick 420 of Earth's first stage, the ship not drawn) is the same every run | The browser game stays the reference it is; a page picture that changed between runs could not be compared |
| C3 | Starting art passes only the converter's alpha and 15-bit steps, never its ramp step | The existing Fighter has 33 colors (five materials, each its own 5-step ramp, and tinted outlines); four ramps would merge its three grays and it would no longer be the existing sprite. The banking frames came out with up to 63 colors that were not 15-bit (the browser game tints them with a partly transparent fill) and are snapped |
| C4 | The converter's ramp rule: main colors are found by tint (color with brightness divided out) among pixels bright enough to have a sure tint; four ramps unless told, six at most; a picture with no more than five colors a ramp is left alone; one outline color a ramp | The design left the rule to the plan. Tint keeps a material's dark and light pixels in one family; leaving ramped pictures alone makes the converter safe to run twice |
| C5 | Only the CHIMERA and Earth's seven enemy types are brought across; `--enemies` brings others | The registry lists what the game loads; four unused enemy types and eight unused hulls would be clutter until a planet needs them |
| C6 | Placeholders live under `assets/placeholder/`, and a test holds that a picture is there exactly when its status is `placeholder` | A placeholder cannot be mistaken for chosen art by its path, and approving one is a visible move |
| C7 | The font is a sheet of 8 x 10 cells, 16 to a row, with its layout as data (`data/art/font.json`): cell, columns, advance, characters | Phase D can draw text from data whatever font he picks; another font is another sheet and layout |
| C8 | Textures import with `process/fix_alpha_border` off (`project.godot`, held by `test/unit/test_pack_settings.gd`) | Godot's default writes neighbor colors into absent pixels. With nearest filtering it shows nothing, and with it off a loaded picture is byte for byte the file, which a test now checks |
| C9 | The Blender take is one file that runs outside Blender (find it, run it, convert) and inside it (build, render). The model is in sprite pixels, rendered at eight times size with EEVEE, a sun from the top left and a cool fill, then reduced by the converter | One command, nothing to open by hand; rendering large and reducing by whole blocks is the converter's first step, so edges are decided by the half-alpha rule and not by Blender's filter |
| C10 | `tools/art/rd.py` is the project's own small Retro Diffusion client though the session also has a plugin for the service | The request is a file in git, the result has a written record of cost and balance, and the rule that nothing is spent without `--yes` is held by a test. The key is read only from `RD_API_KEY`, the plugin's own variable. The names of the fields in the service's answers could not be checked without a key and are read tolerantly |
| C11 | Takes are pasted into a browser-game screenshot cut to 256 x 224 around the ship | The browser game's screen is 424 x 240; the cut shows the ship at the size and share of screen it has in the new game |
| C12 | `tools/review/build_art_takes.py` makes the pictures and hands an ordinary description to `build_page.py` | One page template and one answer format for every approval page |
| C13 | `tools/test_fast.py --changed`: a change under `assets/` calls for `test/unit` and `test/tools` | Those hold the registry, the pixel rules and that every picture loads |
| C14 | Upkeep: this file held two copies of itself (the second from a bad write in Phase B); they are merged, every row of both kept | A fault met in passing |
| C15 | The approved font is `assets/font/font.png` with its layout `data/art/font.json`; the importer leaves both alone once the registry says the font is approved | He approved it on 2026-12-04. A re-import must not bring his font back as a placeholder |
| C16 | `rd.py` follows the service as it really is (checked live, 2026-12-04): a request is answered with a task id, printed at once, then polled; pictures come inline, as links, or from the request log; `fetch <task id>` saves a paid job at no cost and `recent` lists the account's jobs. The answer-field guesses of C10 held for the balance and the estimate and were wrong for the pictures | The first paid request was accepted and charged while the tool, expecting the pictures in the answer, reported an error. Nothing was sent twice: the job was found with a free listing and saved. The Last Shogunate's tool was read for the polling paths |
| C17 | The key stays out of the tool: `rd.py` still reads only `RD_API_KEY`, and a session fills that for one command from `~/.config/retrodiffusion/api_key`, the file The Last Shogunate made | The owner pointed to where the key already is. One key file on the PC, no second copy, and the tool's tested rule (environment only, never written) is unchanged |
| C18 | The four Retro Diffusion pictures were passed through the converter with five ramps and no outline: each already had 17 to 24 colors and its own black outline, so only 15-bit rounding applied. Known weakness, listed in the roadmap: with four ramps one picture's dark navy canopy joined the gray family, because main colors are founded only on pixels of brightness 48 or more | Showing them as drawn is the honest take; the weakness matters for Blender renders with dark saturated parts and is to be fixed before Phase F's art |

### Phase D (2026-12-04)

| # | Decision | Why |
|---|---|---|
| D1 | The order of one tick is fixed and written down (`docs/designs/phase-d.md` section 2): spawn, ship, targets, bullets, hits, end, `state` and `sum` | Repeatable play needs one order; the design named the parts and not their order |
| D2 | Hit points and damage are whole numbers: a `fighter` has 2, a twin-cannon bullet does 1 | The browser game used halves (hp 1, damage one half). Whole numbers are exact and read plainly in data and events |
| D3 | The stick moves one step on each axis and a diagonal is not slowed; the gun fires while fewer than `cap` of its bullets are live (so a pair can make six) | Both are the browser game's own behavior, kept so the first look feels like the ship he knows. Either is one line of data or code to change when he has flown it |
| D4 | The design's "starting numbers scaled to 256" (speed 2.4, hit 4) are the browser game's numbers unscaled, and are used as written. The ship therefore crosses the 256-wide screen in about 100 ticks, where the browser game's took about 170 | The design fixed them as starting numbers. Whether the ship is too fast for the narrower screen is feel, and feel is his: raised with the first look |
| D5 | Which file an id means is one table, `data/art/asset_map.json`, read by the game and by `tools/art/registry.py --stage` | A placeholder's path changes when it is approved, so a naming rule would break; two readers of one table cannot disagree, and a test on each side holds the fixture stage to one list |
| D6 | Three stored recordings (seeds 1 to 3), not twenty | The bot test flies seeds 1 to 20 live on every full run; twenty stored files of one stage would add review noise only |
| D7 | A flight by hand gets its play seed from the clock, outside the simulation, and the recording keeps it | Each flight differs, and any of them can still be replayed exactly |
| D8 | The journal is off whenever there is no screen (tests, bot runs), on from source, and in a build on any branch but `main`; it writes to `journal/` beside the program, or `tools/out/journal/` from source. Recordings (F9) and captured frames follow the same rule | The design said "beside the game"; from source there is no "beside", and `tools/out/` is where tool output already goes |
| D9 | The drawing finds where to draw a burst by noticing a target that was on screen and is gone; play events carry no positions for it | Events stay whole numbers and ids as designed, and the drawing still needs nothing from the simulation but its state |
| D10 | Shots, bursts and the star backdrop are plain blocks and dots drawn by code in 15-bit colors | They have no art until Phases E and F, and no art may be made or picked without the owner. They are not pictures, so they are not in the registry |
| D11 | The boot scene takes `--bot` (the policy bot flies) and `--capture <ticks>` (save one frame and quit) | A session can look at a stage without the owner's hands or his screen. A first attempt to grab the window from outside caught his desktop instead; the game saving its own frame cannot |
| D12 | The policy bot repeats its last input one tick in eight, from its own random source | Without it every seed flies the same against a stage that draws few random numbers; with it the 20 seeds differ, as 20 flights by hand would |
| D13 | Positions and speeds in the simulation are plain decimal numbers, never `Vector2`; the purity test forbids it along with the clock, files, nodes, `Input`, global random functions and the autoloads | Godot's `Vector2` holds 32-bit numbers; plain numbers are 64-bit, and one kind of arithmetic everywhere is easier to keep repeatable |
| D14 | Every fault in the data is found before a simulation is built (`SimData.problems`), as sentences; a stage with faulty data shows "DATA FAULT" and builds nothing | The design asked for data checks as tests; the same check at start-up means a bad edit cannot half-run |
| D15 | The budget test (the tick under 2 ms with full pools) is not added yet | The Technical Plan runs it for a sign-off; Phase D has none. It arrives with Phase F's sign-off |
| D16 | Upkeep: the converter now finds a picture's main colors by tint with the strongest channel divided out, among pixels whose strongest channel is 48 or more | The roadmap's listed fault (C18): a dark navy canopy joined the grays. A test holds a navy patch on gray to its own ramp |
| D17 | Fire is SNES B and the special is SNES A (the owner, 2026-12-04; the design had them the other way). Pad buttons are bound by position, and a pad that reports the wrong positions gets its own layout by pad id in `data/input/pad_bindings.json`, applied when a pad connects. The owner's pad (it sends B and A swapped) is in that file, copied from The Last Shogunate's shipped layout | His word, and where he said the mapping was. Positions are what Godot reports; the first build already had fire on the bottom button by position, but his pad sends that button's number for A, so on his pad fire was on A |

### Phase E (2026-12-04)

The plan is `docs/designs/phase-e.md`. What is the owner's (the second guns, the special) is in `docs/decisions.md`.

| # | Decision | Why |
|---|---|---|
| E1 | The damage scale is doubled: the twin cannon's bolt does 2 and the `fighter` enemy has 4 hit points | Damage stays a whole number (D2), and the Guardian's pellet has to be weaker than the Fighter's bolt |
| E2 | The laser does 8, where the browser game's did 1.2 against the twin's 1 | There the Battloid's gun was weaker than the Fighter's; the owner's rule is that the Battloid is very strong. A starting number, his to tune by play |
| E3 | "Armored" is one plate that takes a hit as a Battloid and mends 600 ticks later; the ship is not thrown out of the form. A hit a plate takes is an `armor` event and is not counted in `hits` | The browser game's rule threw the ship out of the form and locked it, which is the silencing mechanic he put off to Phase L. Shown to him on the Phase E page with the other choices |
| E4 | Changing form is at once, and the gun's wait belongs to the ship, not the form | Phase D's rule, kept: with one wait, changing form cannot fire a second gun early. The browser game's 14 slowed, silent ticks are left out until he has flown the plain rule |
| E5 | A bullet's behaviors are optional fields on the bullet (`pierce`, `life`, `blast`, `sway`, and from E22 `scatter`); a fan is written out as its bullets. `homing` and a gun-level `beam` are fixed as formats and built only if a picked gun needs them. An unknown field is a data fault | One bullet type and one hit loop serve every gun; data that names a behavior the game lacks cannot half-work |
| E6 | A blast tests the nearest point of a target's box against its radius, and goes off when its bullet ends on a target or by its `life`, never when the bullet leaves the field | The game's own collision code, boxes and one circle; a bomb flown off screen should do nothing |
| E7 | Withdrawn the same day: the `ground` bullet field and its rules, built from the design's "ground-capable" rule | The owner: no ground targets in top-down. See E15 |
| E8 | Withdrawn with E7: the check that a ground enemy is in reach of some form | |
| E9 | A flight's loadout is one gun per form: `Simulation` takes picks and falls back to a form's first gun; `stage_start` names the three; a recording has a fifth header line, `guns a b c`; the journal version is 2 | A recording must replay with the guns it was flown with |
| E10 | Until the hangar and Phase F's stage list exist, a loadout screen before each stage picks the guns (D-pad and fire only); `--guns a,b,c` does it for the game and for `tools/bot_run.gd` | The design's switches belong to a list that does not exist yet; he needs a way to fly all six guns with the pad alone |
| E11 | A second proving stage, `fixture_ship`, is what the game starts: a crowd, a line and one heavy target (and, until E15, two ground guns), on placeholder pictures the import already brought. `fixture_min` is unchanged | Each form needs something that is its job; the Phase D stage has one kind of enemy |
| E12 | The policy bot changes form by the role table: Battloid for a target that started with 16 hit points or more (and it closes to 70 below it), Guardian for three or more targets on the field, otherwise Fighter; it stays 45 ticks in a form. At one shield with a hit coming it uses the special | Phase D's plan promised it; stored recordings then cover all three forms and guns |
| E13 | Stored recordings are listed as (stage, seed, guns); a recording flown with other than the first guns has them in its file name | So the second guns get stored event lists of their own |
| E14 | A shot is a block the size of its hit box in its form's color (Fighter yellow, Guardian green, Battloid orange), a blast a square ring; a plate breaking plays the approved `armor` sound, the same as a hit | Plain blocks by code until effects have art; no sound is picked: the plate has none of its own until he chooses one |
| E15 | A top-down stage that spawns a ground enemy is a data fault; enemies keep `layer` for side-view | His rule made impossible to break by a data edit; side-view's ground targets arrive in Phase G |
| E16 | The special is data on the hull (`special`: kind, uses, damage, safe_ticks, wait_ticks). It goes off on a fresh press; "on the field" means inside the field's bounds; it is a `special` event (uses left, bullets cleared, targets hurt) and its kills are `kill <type> special`. A refused press is no event: a flag for one tick, for the sound | His numbers stay data he can tune; events stay what changed play, and a refused press changes nothing |
| E17 | The simulation lists, for one tick, where something was hurt and not destroyed (`struck`), as it does blasts; the drawing makes sparks from it and the sound plays `hit` once a tick | Play events stay few (a hit is not one), and the drawing still only reads |
| E18 | A change of form is drawn over 12 ticks by squashing the old picture to a line and opening the new; the simulation's change is still at once | He asked for an animation; in-between frames are art and wait for Phase F. A view-only stand-in changes no play rule and no recording |
| E19 | The Guardian rule is held by a test on the data: every Guardian gun has a bullet from the nose flying straight and bullets from each side flying outward | A later gun cannot quietly break his rule |
| E20 | A target keeps the hit points it spawned with (`hp_max`) | The bot must still treat a nearly destroyed heavy as heavy; a hit-point bar will need it in Phase F |
| E21 | The build stamp ignores `Playtest Notes.md` when it judges uncommitted changes, and each build adds its heading to that file; the build number is shown under PAUSE and on the loadout screen | His two requests of the day; his notes must not mark every build as changed |
| E22 | `scatter` on a bullet: radians either side of its line, drawn in thousandths from the play random source, one draw a round | The vulcan's stream. The play source keeps a recording exact; a gun with no scatter draws nothing, so other guns' recordings do not move |
| E23 | The gun's sound plays at most once in 6 ticks | The vulcan fires 20 rounds a second; the browser game also skipped shots' sounds for it |

### Phase F (2026-12-04)

The plan is `docs/designs/phase-f.md`. What is the owner's (the stage's plan, every picture and sound, the sign-off) is in `docs/decisions.md`.

| # | Decision | Why |
|---|---|---|
| F1 | A boss is data (`data/bosses/bosses.json`): a parent that flies in on a line and then holds and sways, and parts that are ordinary targets placed relative to it. A part may wait on others (`waits_on`): until they are gone it cannot be hurt and does not fire. The boss is beaten when every part is destroyed, and breaks up over `dying_ticks` | The design's "a parent with child targets", with the browser game's sealed parts. A data check holds that the waiting has no loop |
| F2 | Boss guns fire by programs: a cycle length and steps at fixed ticks, off the boss's own clock, each part `offset` ticks late. Three fire steps: `aimed`, `fan`, `ring`. Nothing in a boss draws a random number, and a test holds that | The owner's rule; the browser game's `PROGRAMS`. A fight is the same every time, so it can be learned and a recording of it is stable |
| F3 | The design's one `boss` event is three: `boss_start`, `boss_part` (which part, by which gun), `boss_end` (ticks from arrival). `stage_start` also names the boss flown and `stage_end` the score. The journal's version is 3 | An event's fields are fixed by its name |
| F4 | "With its boss and without" is a switch on the flight (`Simulation`'s `with_boss`, the stage list's BOSS row, `--boss off`), kept in a recording's sixth header line. Flown without, the stage ends when its planes are gone | One stage file, so the two flights cannot drift apart |
| F5 | The timeline may not take the places the boss's parts need: a spawn beyond `cap - parts` is refused | The design's "a boss's parts always have room" |
| F6 | Boss parts do not ram the ship, and a protected part stops a shot with a dull spark and no sound | The ship flies over a capital ship, as in the browser game. No sound is picked for a stopped shot until the owner chooses one |
| F7 | The score is the points of what guns and the special destroy (a rammed plane pays nothing) | The design's top row shows a score; nothing is bought with it |
| F8 | The stage list replaces the loadout screen: stage, boss on or off, each form's gun, START. A stage is offered when its data has a `name`; proving stages come last | The design's "stage list with the gun switches" and sign-off item 3 |
| F9 | PAUSE, FAILED and CLEAR are panels with choices (RESUME, RESTART or RETRY or AGAIN, STAGE LIST), picked with the D-pad and fire. The runner tells the boot scene the choice; the panel after an ending opens 45 ticks late | Defeat and clear must lead back to the stage list with only the pad's buttons, and a held fire button must not choose |
| F10 | The HUD's marks are blocks and letters drawn by code, and the test boss is drawn as plain blocks | No art may be picked without the owner; both are replaced by approved art |
| F11 | The busiest loop of a tick, the player's bullets against the targets, has its box test written out in place and asks a bullet's already-hurt list only when it has one. The rule and every stored recording are unchanged | The budget test's first run in the exported build was 1.99 ms of 2.0. With this it is under 1 ms from source. It is not the design's "sort by position", which is still held back until the budget fails |
| F12 | The budget test fills the pools itself each tick (targets that cannot be destroyed, slow bullets) on a stage that never ends, and is started by `--budget` in the exported game; `tools/budget.py` reads the result. Only a run of the exported build can pass | The design's numbers (100, 200, 40 live; five runs of 600 ticks; the median) need a state no real stage holds for 600 ticks |
| F13 | `--capture` takes a list of ticks and `--replay <file>` flies a recording, so a sign-off page's frames are the same every run (`tools/capture.py`) | The design's frame-capture tool; frames from a bot flight alone would move whenever the bot does |
| F14 | A stage's shortcut is a `Play <name>.cmd` at the root, written by `tools/make_shortcuts.py` from the stage's `shortcut` field and held to it by a test | "The stage's shortcut as a full path" for every later mode, with nothing to keep in step by hand |
| F15 | The sign-off page marks an item MET only when its evidence is in hand: a suite line not given, a budget run not made or a registry check that fails is NOT MET. Item 4 is marked for the owner's play | The design: "a skipped run does not count as a pass" |
| F16 | The CHIMERA is one Blender model whose three forms are poses of shared parts, none of which grows from nothing: a part a form hides is tucked under another, and the wings only turn about their pivots (`tools/art/blender_ship.py`; `tools/art/ship_anim.py` makes the page's moving pictures): banking is the model rolled, and an in-between frame of a change of form is a pose part of the way from one form to the next | The owner asked for a change of form that animates from one form to the other; poses that can be mixed give those frames with no extra modelling, and a change to a part shows in every form |
| F17 | A change of form shows its in-between frames, four a change, three ticks each (`StageView.morph_frame`; the frames are `change_to` in the asset map); a change with no frames in the map still closes and opens as before | The owner approved the ship as a package with its changes. The 12 ticks of E18 are kept, and the play rule is unchanged: the form, its speed and its gun change at once |
| F18 | The approved ship is in `assets/ships/`, written there by `python tools/art/blender_ship.py --out assets/ships`. The browser game's top-down ship pictures stay in `assets/placeholder/ships/`, marked placeholder and loaded by nothing | They are the output of `tools/legacy_export/import.py`, which would write them again; the side-view pictures beside them are still in use |
| F19 | A sound page can play a gun's sound as the game does: a take's `burst` repeats it 0.1 s apart (`tools/review/build_audio_page.py`) | The owner asked for a machine gun; that is a rhythm, and one round alone cannot be judged |
| F20 | Flight is data in one new curve, `legs` (`[[ticks, across, forward], ...]`, the last leg kept); a timeline entry's `mirror` flips a path across (`SimPath`, `SimTarget.flip`) | One curve writes the dive that levels out, the park-and-leave, the V's break and the heavy that lingers, which the browser game wrote as code per behavior |
| F21 | A pattern's bullet may be turned (`turn`) and start to one side (`side`); a pattern may fire in bursts (`burst: [count, gap]`) and take turns between lists of bullets (`volleys`) | The plan's fan, curtain, sniper burst and the heavy's fan-then-curtain, all without new bullet flights. Still no random draw after a plane's first shot |
| F22 | A plane may launch planes (`launch` on its timeline entry): from where it is, every other one mirrored, counted in `spawned`, refused like any spawn by a full pool, and never after it is destroyed | N2. `SimStage.total()` counts them, so the pool check still covers the worst case |
| F23 | A group that pays a bonus is a timeline entry with `bonus: {name, points, drop}`; the bonus is paid on the kill of its last plane if none got away. Events `bonus`, `drop`, `pickup`; journal version 4 | F9, and the owner's rule that the red squadron drops a shield item. The item (`SimPickup`) drifts down and is taken by touch; it never raises shields above the flight's start (`Simulation.shields_max`) |
| F24 | The enemies' hit points went down by 2 at the owner's word, so every stored recording was re-made; the diff shows fighters falling to one twin-cannon bolt and nothing else new in the old stages | A play-rule change. The policy bot now goes under an item when it is short of shields |
| F25 | Drawing only, no rule: enemy shots are colored by kind (aimed red, straight blue); the boss is a long hull whose destroyed parts stay as burning wrecks; the boss is seen far below during the stage's `sighting`; the field shakes by distance (`Settings.shake`, the PAUSE panel's line; its direction comes from the tick, so captures repeat); the ship blinks slowly then fast | N1, the long hull, F14 parts 1 and 3. None of it touches the simulation, so recordings do not move |
| F26 | The stage's song plays through `StageRunner.music` when the stage names a song the asset map knows; it plays on through a pause | Progressive B is approved for planet 1's top-down stages. A proper music player (intro, loop points, fades) is Phase K's |
| F27 | The gold and red fighters are the fighter's picture drawn with a tint (`enemy_tint` in the asset map) | Placeholders until the enemy art page; a tint is not final art |
| F28 | The Battloid pictures he turned down moved to `assets/placeholder/chimera_blender/` and are placeholders again; the Fighter's and Guardian's stay approved in `assets/ships/` | The registry's rule that a placeholder lives under `placeholder/` and nothing there is approved. The game still needs a Battloid to draw until he picks the new one |
| F29 | Shots, enemy shots, the bomb and items are pictures under `effect` in the asset map, drawn by `StageView` at the thing's position; a thing with no picture there is still a block. A hit box is unchanged by its picture | His note that shots looked drawn pixel by pixel. Drawing only: recordings do not move |
| F30 | An enemy banks by how far it moved across this tick (`StageView.moving_across`, 0.45 pixels or more), from `enemy_bank` in the asset map: one frame each way | His note that enemies animate when turning. The simulation holds no heading; the drawing reads it from two positions, so nothing in a recording changes |
| F31 | A kill worth 300 points or more, and a boss part, play `event_sound.big` (BOOM) | He chose BOOM for "a heavy enemy or a boss part" on 2026-12-03; it was installed and never played |
| F33 | A boss is one of two kinds: `enter` (flies in and holds, as before) or `pass` (`{across, length, speed, turn_ticks}`: a hull flown over in passes, `SimBoss._move_flown`). A part of a flown hull is protected while off the field or while the hull comes about; enemy fire is cleared as a turn starts; the boss's clock stops during a turn; an `aimed` step fires only from a gun at least 24 up the field from the ship. New event `boss_pass [boss, pass]`; journal version 5 | The owner's call of 2026-12-04; the old game's capital ship is the model. Both kinds are kept so a later boss may hold |
| F34 | A boss's pictures are in the asset map under `boss.<id>`: `hull` and `parts.<look>.{whole, wreck}`; a part's look is its id up to the first underscore. A boss without them is drawn as blocks (the proving boss). The hull turns with the pass; the parts' pictures do not (their lean and light stay the screen's). Coming about is drawing only (`StageView.hull_place`) | One table for every picture; the proving stage needs no art |
| F35 | Boss parts are drawn leaning (`blender_enemies.leaned`: a point moves 0.6 of its height up the picture, and casts a solid shadow to the lower right) | A straight-down view cannot show height; the owner called the guns and bridge flat |
| F36 | The ship has a `facing` (1 up the field, -1 down it) and can `come_about`: `turn` ticks in which it is carried to the mirrored row, slides across only, and cannot fire or change form; its shots' forward offsets and speeds are multiplied by `facing`. A flown boss's hull runs down the field, waits `turn_ticks` while the ship comes about, then runs back up (`SimBoss.way`); it is never turned, so parts keep their places (replaces F33's half turn; `StageView.hull_place` is gone). Beaten while flying back, the ship comes about once more | The owner, 2026-12-04: "hull comes back up from under me" |
| F37 | A gun block may have `charge`: fire must be held that many ticks (counted only when the gun's wait is over), then it fires and the count starts again; letting go, changing form or coming about loses it (`SimShip.charge`, `charge_full`). The laser's shot leaves from the right-hand gun | The owner's charge-and-release laser |
| F38 | Volumes are `Settings.music_volume` and `sound_volume`, 0 to 10, kept in `user://settings.cfg` (never read or written with no screen, so tests and bot runs are always full) | His pause-menu note |
| F39 | The stars' scroll is the view's own running sum (`StageView._scroll`), not the tick, so it can slow, stop and reverse while the ship comes about | F36 |
| F40 | Coming about no longer carries the ship: `SimShip.turn_step()` only counts the turn down and flips `facing`; the ship keeps its row and still slides across | The owner, 2026-12-05 ("Leave my ship where it is when it comes about"); replaces the carry in F36 |
| F41 | A gun with `charge` charges by itself every tick it is in hand (not while coming about), waits full, and fires on the first tick fire is held with the charge full; taking a form starts its charge from nothing. The laser's `charge` is 30 | His note on build CA4DC90; replaces the held charge in F37. Starting from nothing on a change of form stops a free shot from flicking forms |
| F42 | The armor plate is gone from the rules, the data, the HUD, the sounds and the journal tools: no `armor` block in a hull, no `armor` event, no `plates`/`mend` on the ship. Journal version 6 | The owner, 2026-12-05; replaces E3. Code for a rule nobody flies is upkeep with no use |
| F43 | Volume scale 2: MUSIC plays its file as rendered at 7 (`MUSIC_UNITY`), SOUND at 30 (`SOUND_UNITY`, so 10 is a third); a new player starts at 7 and 6; levels saved on the first scale are dropped | His note: his liked MUSIC 10 and SOUND 2 should sit at 7 and 6 |
| F44 | Tests: the Python tool tests run beside GUT's one Godot, and an answer that takes long to work out (a whole song rendered to measure it) is kept in `tools/out/test_kept/` under a hash of every file it comes from (`test/tools/kept.py`), so it is worked out again only when a song or the sound tool changes. Everything but the bots: 231 s before, 21 s after | His note asking for faster tests. One test rendered every song on every run and took 180 s |
| F45 | A flown boss's engine flames are the view's alone: the asset map's `boss.<id>.engines` gives the frames, the ticks a frame is held and each nozzle's mouth in the hull picture's pixels; `StageView` draws a flame standing on each mouth, past the picture's edge if need be | The owner approved Blender engine flames and asked for them on the slab, 2026-12-05. Flames change no rule, so nothing of them is in `data/bosses/` or the simulation |
| F46 | A gun with `charge` is idle at 0; fire held with the charge at 0 sets it to 1, it then counts up by itself and fires when full (and the wait is over), held or not; fire still held starts the next. Replaces F41 | His note of 2026-12-05: "the laser shouldn't automatically charge" |
| F47 | `SimTarget.hurt_at` is the tick a target last survived a hit. The view draws a boss's part washed to white for 4 ticks after it (`StageView.part_flashes`), and the sound player plays `event_sound.boss_struck` (the `bossHit` he chose) in place of the ordinary hit when a part was hit that tick. No event is added | His note: a hit on the bridge showed only on the HUD bar. The spark was too small to read on a part 41 pixels wide |
| F48 | The input byte's eighth bit, unused until now, is `TRANSFORM_BACK` (the pad's L, the form before); `TRANSFORM` is the pad's R. A recording made before this never has the bit set, so every old recording still reads | The owner, 2026-12-05: L and R change form in place of Select. Using the spare bit keeps the record one byte |
| F49 | There is one shortcut, `Test Chimera Wing.cmd`, which opens the build's stage list. The per-stage shortcuts, a stage's `shortcut` field and the tool that wrote them are removed. Replaces F14 | The owner, 2026-12-05: two shortcuts that differed only in where the list started were one too many |
| F32 | The approved Blender tools install with `--install` (`blender_shots.py`, `blender_enemies.py`, `blender_explosion.py`); the browser game's enemy pictures stay in `assets/placeholder/enemies/`, loaded by nothing in top-down | As F18 for the ship |
| G1 | The simulation and a boss ask a mode object, `SimMode.of(stage mode)` (`scripts/sim/modes/sim_mode.gd`), and never a rule set by name: start, `move`, `off_field`, `grounded`, the axis the ship faces along (`axis`: 1 in top-down, 0 in side view) and the field's length on it (`span`). `SimTopDown` is unchanged and every stored recording replays unchanged | Side view could not be added while `Simulation` and `SimBoss` named `SimTopDown` in fourteen places. One object keeps the ring and behind-the-ship modes to one new file each |
| G2 | Side view (`SimSideView`): `x` is forward, `y` is up; ground at up 24; the ship starts at (48, 124), keeps 8 from the edges and 10 above the ground; a bullet of either side that reaches the ground ends there (its blast goes off) | The design's section 4. The stick needs no new mapping: left and right are the `x` axis in both modes |
| G3 | Facing turns a gun's `from` and `velocity` about the mode's axis; a flown boss runs along it; its aimed step asks whether the gun is ahead on it; a boss step in side view is the top-down step laid on its side (`SimBoss.volley_along`: "down the field" is back toward the ship's side, an angle turns upward); an item drifts back along it | One rule for coming about and for fixed programs in both modes, so METHYL PICKET's programs can serve a fortress |
| G4 | A machine on the ground flies the path curve `ground`: the simulation stands it on the ground line and moves it back by the stage's `scroll` less its own `drive`. A ground enemy on any other path, a ground path under anything else, or a ground enemy in a stage with no `scroll`, is a data fault | The scroll is the stage's, so a path cannot carry it; the backdrop reads the same number and never sets it |
| G5 | The missile is a target, not a bullet: enemy `missile` on the path curve `seek` (it turns toward the ship by at most `turn` a tick for its first `ticks`, then flies straight), launched by the missile site's `launch`; it hurts by ramming | His word: "the player should be able to shoot them down". One kind of target with one take-damage rule already does that; a bullet that could be hit would have been a second rule |
| G6 | Flak is the bullet kind `flak` with the flight `rise` (straight up the screen). In side view a `straight` shot flies back along forward and a pattern's `side` is a height (`SimPattern.velocity_along`). A sine path's sway moves from the pair's first number to its second (`SimPath.sway`), so a weaving plane weaves up and down | The top-down patterns and paths serve side view with their axes exchanged (`side_<name>` paths are the top-down ones turned); nothing of top-down changed |
| G7 | A boss's part may have `launch` (planes it sends by the boss's clock while fewer than `max_up` are up), `optional` (not needed to beat the boss; it goes when the boss does) and `bonus` ({name, points, after}: paid when it is destroyed after the parts named). A boss may have `passes_bonus` ({par, points}): paid at `boss_end` when it took `par` passes or fewer. Planes still up when a boss is beaten are removed and are not kills | The lift, the radar mast, TOWERS FIRST and PASSES he took on the plan page; all four are data, so a later boss uses them without code |
| G8 | The view draws side view from the same `project` (screen x is the first number, the second runs up the screen). An enemy's side picture already points left and is not turned; the ship flying back is mirrored left to right; a shot's picture, which points up, is turned to its flight (`StageView.shot_turn`); a fortress's picture stands on the ground line (`sink` pixels under it) and a destroyed part slides down into its wreck over 36 ticks. An enemy with no picture is a block the size of its hit box | One picture a shot serves both modes (rotation is allowed by the art rules). The plain backdrop (sky bands, hills, ground) is a placeholder until he approves one |
| G9 | The bot in side view (`PolicyBot._next_side`) steps across the flight of what will touch it (up or down from a level shot, back or forward from a rising one), flies level with a plane and 46 above anything low, and takes the Guardian for anything within 30 of the ground | Stepping only up and down, it cleared SURFACE STRIKE on 0 seeds of 12: most hits were aimed shots from tanks under it |
| G10 | A capture draws its frame with `RenderingServer.force_draw` and no longer waits for the next frame | A covered or minimized window is never drawn by the engine's loop; a capture waiting for that frame hung twice on 2026-12-05 |
| G11 | The HISTONE BUNKER's core takes 360, not the plan page's 120, and three more waves end the stage at about 3:20 | With 120 the bot's fight lasted 28 seconds and the mission 3:43; the exit check is 4 to 5 minutes. With these the bot's two clears of twenty are 4:05 and 3:16 without the boss; the bunker alone takes it about 50 seconds and three passes. His towers still take 8 by his rule. Told to him with the build |
| G12 | A side-view backdrop is a data file, `data/art/backdrops/<id>.json` (bands of sky; layers of `hills`, `mesas`, `skyline` or `clouds`, each with its pace as a share of the ground's, its heights drawn once from its own seed; the ground's colors), named by the stage's `backdrop` and found through the asset map, so the registry holds its status. `--backdrop <id>` on a capture draws another one. A stage with none gets the plain stand-in | The design has backdrops drawn by the game; as data, a take is a file he can approve and a later planet is a new file, not new code |
| G13 | A machine on the ground is drawn with its picture's foot on the ground line whatever its hit box; its hit box stands on the line too | The second takes are larger than their hit boxes, and a picture centered on a hit box sank into the ground |
| G14 | The side-view Battloid is its own standing model (`tools/art/side_models.py`), not the top-down model turned: the frames between it and the other forms pass from the flying model rising to the standing one crouched | The top-down model has almost no depth (it is seen from above), so stood up and seen from the side it was a plank; he asked to see head, arms, legs and gun |
| G15 | A backdrop layer may be a picture (`"kind": "picture"`, `file`, `pace`, `mirror`, `drop`), and the ground may be one (`ground.file`, `mirror`, `rise`): a strip repeated along the screen, standing on the ground line, run back at its share of the ground's pace. With `mirror` every second copy is turned left to right. A stage's assets include its backdrop's pictures (the game and `tools/art/registry.py`, the same rule) | The owner: "Use RD for making the foreground and backgrounds", the foreground a little faster. A bought picture's ends do not meet; turning every second copy makes each edge meet its reflection without painting on bought art, which he forbade |
| G16 | A picture on an approval page may name its own enlargement (`"scale"`; 1 shows it once) | A 512-wide backdrop at x4 is 2048 wide |
| G17 | A backdrop layer of kind `drift` scatters its pictures (`files`) over a `span`, one in each of `count` equal shares, from the layer's seed, and runs at its `pace`; dust and smoke are `effect_side_view` frames drawn by the view (dust behind a ground machine whose path drives, smoke over a fortress part once it is down). The bunker's pass is 512 and no wave was added | The owner's yes to Blender clouds, dust and smoke between the far picture and the ground; looks only, the simulation knows none of it. With the base at two screens the bot needs five passes, and the mission measures about 4:21 |
| G18 | A side-view sprite is made in Blender from the picture the owner picked: a block for every pixel in its color (rounded to 15-bit), thicker toward the shape's middle, parts cut out by boxes and hinged; a frame is rendered four times too large and each pixel takes the color most samples show, moved to the nearest color of the picture; a roll is the picture narrowing and then mirrored | His word to make his picks in Blender with the same detail: level, the model is the picture pixel for pixel, and turning and posing cost nothing. A model has no top or underside, so coming about is the weak frame set |
| G19 | The CHIMERA from the side is one modelled rig (no picture in it): parts hung from one another at hinges (chest; nose, head, backpack with wings; thigh, shin, foot; arm, forearm; gun pod), a form is a pose (turns at the hinges, the chest's place and turn, where the head, shoulders and gun sit) and an in-between frame mixes two poses evenly; eight frames between forms over the same 12 ticks. Each color is three flat tones chosen by the light (no shadows), every shape has a dark grown shell, and a one-pixel dark line is put round the finished frame | The owner: no bought picture in the ship; the Blender model must work from the side and still transform; his picks are a guide. Flat tones and an outline are what made the guide read as a 16-bit sprite where the first lit-and-reduced renders did not |

