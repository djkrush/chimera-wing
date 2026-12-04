# Chimera Wing: technical design

The technical plan of `docs/designs/chimera-wing-godot-foundations.md`, kept current as the code changes. Where
this file and the design differ, this file describes what is built and "Decisions made while building" says why.
Phase A and the sound tool of Phase B exist; sections 3 to 11 describe what Phases D to G build.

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
| Controls | D-pad, A, B, Select, Start (table in section 6) | Keeps a phone version possible |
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
    spread shot (Guardian) and laser (Battloid). In Phase E the owner picks a second gun for each form, so
    the hangar has a choice of two per form, all owned from the start. Until the hangar exists, the
    proving-ground list has a switch per form that picks which of the two a stage is flown with.
*   **Special.** One, refilled at takeoff. Proposed: a bomb that clears enemy bullets on screen and damages
    every target in view that can be hurt at that moment. Its details and number of uses are settled in
    Phase E.
*   **Hits.** The ship is not a target in the target list; enemy bullets and enemy bodies are tested against
    its hit shape. A hit costs one shield and gives a short spell of invulnerability; a hit at zero shields
    fails the mission.
*   **Controls.**

| Button | Action | Keyboard |
|---|---|---|
| D-pad | Move | Arrow keys |
| A | Fire (held down fires continuously) | Z |
| B | Special | X |
| Select | Change form: Fighter, Guardian, Battloid, then Fighter again | C |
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
*   **Air and ground.** In top-down, a ground target can be hit only by a bullet marked ground-capable. In
    side-view, position decides: any bullet that reaches a target hits it. A boss's parts can be hit by every
    gun in both modes.
*   **Stages that cannot be won are caught by a data check:** every part a boss part waits on exists and the
    waiting has no loop; every target in a stage can be hurt by a gun the ship carries in that mode.

## 8. Stages

A stage is a data file: a timeline of events in ticks (spawn this group on this path, start the boss, end when
this force is beaten). Enemy paths and firing patterns are named entries in shared data files. A boss mission's
stage is the fight toward the boss followed by the boss, in one mode. Formats are in the Detailed
Implementation Plan.

## 9. The play journal

The journal is a file of JSON lines for reading after a playtest. It is fed from the list of play events; a
separate thread adds the clock time and writes the file, so a busy disk never holds up a tick. It is on in
builds from `develop` and off in builds from `main`. It is off in tests and bot runs, which read the event
list directly and write their results under `tools/out/`.

| Event | Fields |
|---|---|
| `start`, `quit` (journal only) | build stamp, journal version |
| `stage_start` | stage id, mode, seed, hull, the three guns, shields |
| `spawn` | enemy type, position |
| `state` (every 60 ticks) | the random source's state, the ship's position, live player bullets, enemy bullets and targets |
| `sum` (every 900 ticks) | ticks in each form, shots fired, kills, hits taken, most bullets on screen |
| `form` | form changed to |
| `special` | uses left |
| `hit` | what hit the ship (enemy type or bullet kind), form, shields left |
| `kill` | enemy type, gun or special that did it |
| `boss` | boss started; boss part destroyed; boss beaten, with ticks taken |
| `stage_end` | cleared or failed, ticks, hits taken, kills out of enemies spawned |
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
    balance before anything is spent. The owner's pick sets the route for ships and enemies.
*   **Effects** (explosions, shots, shield and special effects) are made in Blender whatever the route.
*   **Backdrops** (starfield, banded sky, scrolling ground) are drawn by the game.
*   **The converter** takes any picture to the game's rules: colors reduced to 15-bit, shades snapped to the
    nearest step of a 5-step ramp built from the picture's own main colors, any pixel under half transparent
    removed and the rest made solid.
*   **Starting art.** The browser game keeps finished pictures of the CHIMERA (three forms seen from above
    with banking frames, and from the side without) and of every enemy from above and from the side. A script
    run in its page writes them out as PNG files; the session drives the page through the browser tools or
    asks the owner to run it. Earth's enemy types there are fighter, bomber, methyl, gunship, sniper, heavy
    and sam. Shots, explosions, engine flames and bosses are drawn by the browser game as it runs and cannot
    be written out; they are made new. The font is a table of dots, not a picture: the script draws its
    characters onto a sheet, and the owner approves the font on the Phase C page.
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

## 15. What exists today (Phase A, and Phase B's tool)

| Path | What it is |
|---|---|
| `project.godot`, `export_presets.cfg` | The project at the hard numbers; one export preset, "Windows", the data pack inside the program |
| `scenes/main.tscn`, `scripts/run/main.gd` | The boot scene: a blank black screen |
| `scripts/autoload/settings.gd`, `input_setup.gd`, `play_journal.gd` | Empty autoloads, filled in Phase D |
| `addons/gut/` | GUT 9.7.1, unchanged from its GitHub release |
| `data/play/journal_version.json` | The journal's version, in one place |
| `data/art/registry.json` | The art registry, empty |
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
# Chimera Wing: technical design

The technical plan of `docs/designs/chimera-wing-godot-foundations.md`, kept current as the code changes. Where
this file and the design differ, this file describes what is built and "Decisions made while building" says why.
Phase A and the sound tool of Phase B exist; sections 3 to 11 describe what Phases D to G build.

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
| Controls | D-pad, A, B, Select, Start (table in section 6) | Keeps a phone version possible |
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
    spread shot (Guardian) and laser (Battloid). In Phase E the owner picks a second gun for each form, so
    the hangar has a choice of two per form, all owned from the start. Until the hangar exists, the
    proving-ground list has a switch per form that picks which of the two a stage is flown with.
*   **Special.** One, refilled at takeoff. Proposed: a bomb that clears enemy bullets on screen and damages
    every target in view that can be hurt at that moment. Its details and number of uses are settled in
    Phase E.
*   **Hits.** The ship is not a target in the target list; enemy bullets and enemy bodies are tested against
    its hit shape. A hit costs one shield and gives a short spell of invulnerability; a hit at zero shields
    fails the mission.
*   **Controls.**

| Button | Action | Keyboard |
|---|---|---|
| D-pad | Move | Arrow keys |
| A | Fire (held down fires continuously) | Z |
| B | Special | X |
| Select | Change form: Fighter, Guardian, Battloid, then Fighter again | C |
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
*   **Air and ground.** In top-down, a ground target can be hit only by a bullet marked ground-capable. In
    side-view, position decides: any bullet that reaches a target hits it. A boss's parts can be hit by every
    gun in both modes.
*   **Stages that cannot be won are caught by a data check:** every part a boss part waits on exists and the
    waiting has no loop; every target in a stage can be hurt by a gun the ship carries in that mode.

## 8. Stages

A stage is a data file: a timeline of events in ticks (spawn this group on this path, start the boss, end when
this force is beaten). Enemy paths and firing patterns are named entries in shared data files. A boss mission's
stage is the fight toward the boss followed by the boss, in one mode. Formats are in the Detailed
Implementation Plan.

## 9. The play journal

The journal is a file of JSON lines for reading after a playtest. It is fed from the list of play events; a
separate thread adds the clock time and writes the file, so a busy disk never holds up a tick. It is on in
builds from `develop` and off in builds from `main`. It is off in tests and bot runs, which read the event
list directly and write their results under `tools/out/`.

| Event | Fields |
|---|---|
| `start`, `quit` (journal only) | build stamp, journal version |
| `stage_start` | stage id, mode, seed, hull, the three guns, shields |
| `spawn` | enemy type, position |
| `state` (every 60 ticks) | the random source's state, the ship's position, live player bullets, enemy bullets and targets |
| `sum` (every 900 ticks) | ticks in each form, shots fired, kills, hits taken, most bullets on screen |
| `form` | form changed to |
| `special` | uses left |
| `hit` | what hit the ship (enemy type or bullet kind), form, shields left |
| `kill` | enemy type, gun or special that did it |
| `boss` | boss started; boss part destroyed; boss beaten, with ticks taken |
| `stage_end` | cleared or failed, ticks, hits taken, kills out of enemies spawned |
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
    balance before anything is spent. The owner's pick sets the route for ships and enemies.
*   **Effects** (explosions, shots, shield and special effects) are made in Blender whatever the route.
*   **Backdrops** (starfield, banded sky, scrolling ground) are drawn by the game.
*   **The converter** takes any picture to the game's rules: colors reduced to 15-bit, shades snapped to the
    nearest step of a 5-step ramp built from the picture's own main colors, any pixel under half transparent
    removed and the rest made solid.
*   **Starting art.** The browser game keeps finished pictures of the CHIMERA (three forms seen from above
    with banking frames, and from the side without) and of every enemy from above and from the side. A script
    run in its page writes them out as PNG files; the session drives the page through the browser tools or
    asks the owner to run it. Earth's enemy types there are fighter, bomber, methyl, gunship, sniper, heavy
    and sam. Shots, explosions, engine flames and bosses are drawn by the browser game as it runs and cannot
    be written out; they are made new. The font is a table of dots, not a picture: the script draws its
    characters onto a sheet, and the owner approves the font on the Phase C page.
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

## 15. What exists today (Phase A, and Phase B's tool)

| Path | What it is |
|---|---|
| `project.godot`, `export_presets.cfg` | The project at the hard numbers; one export preset, "Windows", the data pack inside the program |
| `scenes/main.tscn`, `scripts/run/main.gd` | The boot scene: a blank black screen |
| `scripts/autoload/settings.gd`, `input_setup.gd`, `play_journal.gd` | Empty autoloads, filled in Phase D |
| `addons/gut/` | GUT 9.7.1, unchanged from its GitHub release |
| `data/play/journal_version.json` | The journal's version, in one place |
| `data/art/registry.json` | The art registry, empty |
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
| `.claude/skills/acen-songs/SKILL.md`, `.claude/skills/song-versions/SKILL.md`, `docs/research/acen-study.md` | How to write a new song idea, how to make versions of one and add a style, and the study they rest on |
| `tools/audio/legacy_capture.py` | The browser game's sound captured in headless Chrome, and the comparison |
| `tools/review/build_audio_page.py`, `tools/review/pages/` | Approval pages of sounds, and the descriptions of the pages sent |
| `data/audio/sfx.json`, `data/audio/songs/` | The sound effects and songs as data |
| `test/tools/test_audio_*.py`, `test/tools/fixtures/audio/` | The sound tool's tests; the fixed short song; the browser game's seven songs as data |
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

