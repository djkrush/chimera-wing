# Chimera Wing: restart in Godot (foundations, ship, top-down and side-view modes)

*   **Author:** Matt Brock
*   **Status:** Proposed (revised 2026-12-03 after two reviews and an owner interview)
*   **Date:** 2026-12-03

--------------------------------------------------------------------------------

## Overview

Chimera Wing is restarted as a new Godot 4.7 game for Windows. The existing browser game stays in the
repository as a reference and a source of starting art; none of its code is carried over. The Last Shogunate,
the owner's other Godot game, is a reference for process and tools; its files are read as guides, not copied.

**Who is who.** The owner is Matt Brock: the author, the only playtester for now, and the one who makes every
creative, style, spending and sign-off call. Claude sessions write the code and tools. "A session" means one
Claude working session, which starts with no memory of earlier ones.

**The first tenet.** The new `CLAUDE.md` opens with this rule, taken from The Last Shogunate: Claude is
responsible for the project's development, maintenance and upkeep. Engineering, tooling, tests and structure
are Claude's calls, made and reported, not asked. Everything creative, style, spending, sign-offs and `main`
stay the owner's, brought to him early and well prepared. Done means working in the game, tested, documented,
merged and cleaned up.

**Three words used throughout.**

*   A **mode** is a kind of play: top-down, side-view, ring, or behind-the-ship.
*   A **stage** is one built level in a mode.
*   A **mission** is what the player flies between a takeoff and a landing: one stage, or for a boss mission
    a stage followed by its boss.

> **Changed by the owner, 2026-12-05.** A planet is two missions, one in space and one on the planet, each ending
> in a boss; ring and behind-the-ship missions get bosses; the phases after F run G, I, J, K, H, L. What follows
> on missions, on phases G to L and on a "simple boss" is kept as written and is replaced by `docs/GDD.md` and
> the phase table and exit checks in `docs/roadmap.md`. The technical plan is unchanged.

**How the game is put together.** The player liberates the galaxy system by system and planet by planet. A
planet takes four missions, each with its own briefing, hangar loadout, carrier takeoff and carrier landing:

| Mission | Objective | Kind | Mode | Target length |
|---|---|---|---|---|
| 1 | Destroy the enemy fighters in space | Action, no boss | Ring or behind-the-ship | 2 to 3 minutes |
| 2 | Fight through to the space boss and defeat it | Boss | Top-down or side-view | 4 to 5 minutes |
| 3 | Destroy the defending forces in the atmosphere | Action, no boss | Ring or behind-the-ship | 2 to 3 minutes |
| 4 | Fight through to the enemy base and defeat it | Boss | Top-down or side-view | 4 to 5 minutes |

*   Every takeoff is with full shields and weapons. Every landing saves the game.
*   A failed mission restarts at that mission's briefing on the carrier.
*   Once a planet is taken it offers repeatable missions (patrol, repel a counter-attack) for earning money.
*   The game ends when the player controls every planet in every system that exists in the build.

**The road to the first milestone.** Each mode is its own phase, worked out on its own and signed off by the
owner before the next begins. Every phase after the first starts with a short **phase plan**: the session that
will build it first reads the browser-game files the phase draws on, then writes the file list and the details
into `docs/designs/phase-<letter>.md`. Two reviews showed why: the parts of this design written from the real
files held up, and the parts written without reading the code they depend on did not. The phases, in order:

| Phase | What | Specified |
|---|---|---|
| A | Foundations: close out the browser game, project, documents, approval pages | This document, file by file |
| B | Sound: the offline sound tool, sound effects, the Acen song skill, first songs chosen | Goal, exit check and starting notes here; a phase plan when reached |
| C | Art test: the CHIMERA Fighter three ways, to choose the art route | The same |
| D | Simulation core, with a ship flying on screen | The same |
| E | The ship: three forms, a second gun per form chosen, one special | The same |
| F | Top-down mode, signed off | The same |
| G | Side-view mode, signed off | The same |
| H | Ring mode and behind-the-ship mode, one at a time | A short document each |
| I | Earth's two bosses: the battleship in orbit and the HISTONE BUNKER | A short document each |
| J | Briefing with the Voss and Mira story, hangar, carrier takeoff and landing with save, title screen and pilot choice | A short document each |
| K | Earth's four missions assembled: **the Planet 1 milestone, played by the owner** | A short document |
| L | A pause in planet building: rebalance, silencing and TET capsules, more specials, shop, star map, repeatable missions | Planned then |

## The Problem

The current game has never been played to the end, cannot be measured and has no tests to protect a change.

*   **Nobody has played it through.** The campaign is 84 planets and roughly 8 to 12 hours of flying. The
    owner's last playtest, in September and October, did not reach the end. Its length, difficulty and money
    curve are unknown.
*   **Its balance numbers cannot be reproduced.** Four rounds of tuning used scripted bots that were never
    saved. Randomness is unseeded, so no two runs match.
*   **It has no tests.** A change is checked by loading the page and watching the browser console.
*   **It was not built for AI-assisted work.** It grew from one prompt and a few follow-ups. One global object
    holds the whole game; the project instructions file is 392 lines that describe the code function by
    function; top-down and side-view logic branch apart in dozens of places.
*   **The owner sees changes only by playing.** A song, graphic or backdrop he dislikes stops a playtest, and
    the time spent reaching it is lost.
*   **The basics were never approved on their own.** Missions were generated in bulk on top of play modes
    that had not been signed off. On The Last Shogunate the owner approved the mechanics before any level was
    built.

The proposed solution is to start again with the method that worked on The Last Shogunate: a small set of
capabilities, each proven and approved, with tests, a saved bot and play metrics from the first commit, and
content added only on top of approved capabilities.

## Goals

For the game as a whole (this document serves them but does not complete them):

*   The owner plays the game from start to finish on Normal and judges its length and difficulty about right
    for another player to try.
*   Other players are asked about difficulty, balance and fun, not about faults the owner would have found.
*   The first milestone is Earth's four missions played by the owner, with briefing, story, hangar, takeoff,
    landing with save, and a title screen with pilot choice.

For the part this document specifies:

*   **A project a new session can work in.** `CLAUDE.md` opens with the first tenet and is under 200 lines;
    detail lives in `docs/`; one roadmap records what is done, open and next.
*   **Repeatable play.** The same seed and the same recorded input produce the same list of play events, with
    no window open.
*   **Tests from the first commit.** A fast command for changed areas and a full suite; `develop` is pushed
    only when the full suite passes.
*   **A saved bot.** A replay of recorded input and a dodge-and-shoot player, both kept in the repository.
*   **A play journal.** One line per event in a file beside the game, written by a separate thread so the
    game's tick is not held up.
*   **Approval before inclusion.** A page builder with which art takes, songs, balance changes and mode
    designs are shown to the owner and his choice recorded.
*   **Sound before the first sign-off.** An offline tool that turns note data into audio files, a set of
    approved sound effects, and a skill that makes Acen-derived songs for the owner to choose from.
*   **An art route chosen by test.** One page comparing the CHIMERA Fighter from Blender, the existing
    sprite, and a Retro Diffusion take, at sprite size; the owner's pick sets the route.
*   **The ship.** Fighter, Guardian and Battloid, switchable at any time, with the CHIMERA's own gun per
    form, a second gun per form chosen by the owner in Phase E, and one special.
*   **Two approved modes.** A top-down stage and a side-view stage, each with the HUD and a simple boss, each
    shown with approved art and sound, each signed off by the owner.

## Non-Goals

*   Porting or matching the browser game: its code, balance, save format and mission tables.
*   Reusing The Last Shogunate's files. They are guides only.
*   Android, iPhone and web builds. Windows only until a release candidate.
*   Galaga-style formation stages.
*   In this document: the ring and behind-the-ship modes, the two Earth bosses, briefing, story, hangar,
    carrier takeoff and landing, saving, the title screen and pilot choice. Each has its own document.
*   Until after the Planet 1 milestone: silencing and TET capsules, more than one special, the shop, the star
    map, repeatable missions, more hulls and guns, rebalancing, Hard mode.
*   Art beyond what the two mode sign-offs need: the CHIMERA in three forms, Earth's enemies in the top-down
    and side views, one simple boss per mode, and the effects those stages use.
*   Commando and on-foot stages, first-person exploring, a generational RPG, squadron management, a pilots'
    lounge.

## Open Questions

| Question | Who decides | Needed by |
|---|---|---|
| **The art route.** Blender, the existing sprites, or Retro Diffusion for ships and enemies. If Retro Diffusion: RD Lite first, upgraded to RD Core or RD Pro only where a picture falls short. | Owner, on the Phase C page | Before Phase F's art |
| **The first songs.** Which Acen-derived songs play in the top-down and side-view stages. | Owner, on the Phase B page | Before Phase F's sign-off |
| **The second gun for each form.** The CHIMERA has one gun per form in the browser game. The Phase E session reads the gun code, proposes a second for each form with what each does, and the owner picks on a page. | Owner | Phase E |
| **The special's details.** One simple special is decided. A bomb that clears enemy bullets and damages everything in view is proposed (the browser game's MEGA CRUSH, which the CHIMERA does not carry there); the number of uses is set in Phase E. | Owner, on the Phase E page | Phase E |
| **Starting play numbers.** Shields, speeds, gun rates and damage, enemy hit points. Claude sets them from the browser game's tables and the bot's runs; the owner judges them by play at each sign-off. | Claude, then owner | Phases E to G |
| **Which approach mode comes first,** ring or behind-the-ship. | Claude | After Phase G |
| **Art before judging the ring and behind-the-ship modes.** Whether those two are first judged on stand-in art, so art is made only for a mode that is kept. | Owner | Start of Phase H |
| **How short takeoff and landing are,** and whether they can be skipped after the first viewing. They happen eight times a planet. | Owner | Phase J |
| **Silencing.** In the browser game an enemy beam locks out the form the ship is in until a TET capsule restores it. It is to be redesigned. | Owner, on a page | Phase L |
| **The economy's unit.** A rule per system is proposed: things to buy worth 70 to 80 percent of that system's pay. | Owner | Phase L |

## Critical User Journeys (CUJs)

### CUJ 1: The owner approves a mode

*   **Given**: One mode's stage is built on `develop` with approved art and sound, its tests pass, and a
    Windows build exists.
*   **When**: The owner starts the stage from a shortcut, flies it in all three forms, and reads the "what to
    try" list.
*   **Then**: He records one of three outcomes: approved, revise (with notes), or left out. There is no limit
    on revise rounds; after the third, Claude brings a check-in page saying what changed across the rounds,
    what is still wrong, and whether more rounds are likely to fix it. The outcome and his words are written
    to `docs/decisions.md` and `docs/roadmap.md`.

### CUJ 2: The owner chooses a look or a song before it is in the game

*   **Given**: A session has two or more takes of a sprite, backdrop, effect or song.
*   **When**: It builds an approval page showing the takes, with the cost of any paid take stated, and the
    owner picks one or rejects all.
*   **Then**: Only the picked take is installed and marked approved. The choice is recorded in
    `docs/decisions.md`.

### CUJ 3: A session checks a change without the owner

*   **Given**: A session has changed play rules or data.
*   **When**: It runs the fast test command.
*   **Then**: Each stored replay is run with no window open and its list of play events is compared, line by
    line, with the stored list; on a mismatch the test prints the first line that differs. The run ends with
    one line: `RESULT: PASS`, `FAIL` or `HUNG`.

### CUJ 4: A playtest becomes a report

*   **Given**: The owner has played a `develop` build, which writes a journal file beside the game.
*   **When**: He asks for a playtest report.
*   **Then**: A page shows time played, hits taken, time in each form, form changes, special uses, failures
    and what caused them, with every number read from the journal.

### CUJ 5: A new session picks up the project

*   **Given**: A session with no memory of earlier work.
*   **When**: It reads `CLAUDE.md`, the changelog and the roadmap's "Now" and "Open" sections.
*   **Then**: It knows what is approved, what is waiting on the owner, what is its own to decide, and which
    commands to run, without reading the code first.

## Technical Plan (Architecture)

Engineering structure is Claude's to decide and report under the first tenet. Where an alternative was
weighed, the Alternatives section says why it was not taken; the owner can overrule any of them.

### 1. Repository and branches

*   The browser game is finished first: `major-gameplay-improvement` is merged into `main`, both are pushed,
    and that point is tagged `js-final`.
*   `develop` is cut from `js-final`. On it the browser game moves into `legacy/` (`index.html`, `js/`, its
    `README.md`, `CLAUDE.md` and `FUTURE.md`), unchanged and still runnable by opening `legacy/index.html`.
    The Godot project sits at the repository root.
*   Claude commits to `develop` and pushes it when the full suite passes. `main` keeps the browser game until
    the owner says to move `develop` into it.

### 2. Hard numbers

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

### 3. Simulation and drawing are separate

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

### 4. Play space and modes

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

### 5. Repeatable play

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

### 6. The ship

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

### 7. Targets and damage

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

### 8. Stages

A stage is a data file: a timeline of events in ticks (spawn this group on this path, start the boss, end when
this force is beaten). Enemy paths and firing patterns are named entries in shared data files. A boss mission's
stage is the fight toward the boss followed by the boss, in one mode. Formats are in the Detailed
Implementation Plan.

### 9. The play journal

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

### 10. The bots

*   **Replay bot.** Feeds a recording's input to the simulation.
*   **Policy bot.** A simple player: it moves away from the nearest bullet that will reach it, lines up on the
    nearest target, keeps the fire button held down, changes form by a fixed rule from the role table, and uses
    the special when shields are at one. It reads only what a player could see.
*   **What its numbers are for:** whether a stage can be cleared, how long it takes, and how those change
    between builds. They are compared with each other, never read as what a person would score. Feel and
    readability are judged by the owner.

### 11. Tests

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

### 12. Approval pages and sign-off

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

### 13. Art and sound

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
*   **Sound.** An offline tool turns song and effect data into audio files. Its target is the browser game's
    sound: the same instruments, and voices that can slide, bend, waver and swell as they do there, through
    the same echo. What exactly it must reproduce is listed in the Phase B plan from a reading of
    `legacy/js/audio.js`; this design does not restate that engine. Looping songs loop from their start;
    short pieces such as the clear and fail jingles play once. Any limit on voices is a new rule for the Acen
    skill to follow, not something the browser game has. The Acen skill writes new songs in that style (1992
    breakbeat hardcore tempo and harmony, original melodies) and builds a page of takes for the owner to
    choose from.

### 14. Documents

| File | Holds |
|---|---|
| `CLAUDE.md` | The first tenet in full, hard numbers, how we work, commands, layout, architecture rules. Under 200 lines. |
| `docs/process.md` | Detail behind the rules: the journal, sign-off, approval pages, tests, re-making recordings. |
| `docs/roadmap.md` | "Now" and "Open", the phase table, and every idea from `FUTURE.md` and the playtest notes with where it stands. |
| `docs/decisions.md` | The owner's decisions with his words and dates. |
| `docs/rules.md` | Standing design rules, one line each. |
| `docs/tech-design.md` | This Technical Plan, kept current as the code changes. |
| `docs/GDD.md` | The game: missions, forms and roles, the story outline. |
| `docs/research/shooters.md` | What earlier sessions learned from other shooters, carried over from `FUTURE.md` so it is not buried in `legacy/`: the list of sources (GameFAQs guides for U.N. Squadron, Carrier Air Wing, Gradius III, Axelay, Thunder Force IV, Radiant Silvergun, R-Type III, Darius Twin and Strikers 1945 II; the source code of two 1942 remakes and three small open-source shooters; reviews of six more) and the idea catalog, each idea with the game it comes from and whether the owner kept or dropped it. New sections are researched and added for 1943, Gyruss and Afterburner, which the catalog does not cover, before the mode that draws on each is designed. |
| `docs/art-audio.md` | The owner's standing art and sound direction: Robotech for ships and portraits, Truxton for mechanical detail, Space Battleship Yamato and Star Destroyers for capital ships, ground fortresses for side-view bosses, machines only; the Acen-derived music style; SNES limits. |
| `CHANGELOG.md`, `README.md` | What changed; the owner's map of tools and shortcuts. |

## Alternatives Considered

Decisions marked "owner" were made by the owner in the brainstorm (recorded in
`docs/designs/chimera-wing-godot-restart.md`) or in the drafting and review interviews of 2026-12-02 and
2026-12-03 (to be recorded in `docs/decisions.md` in Phase A). Decisions marked "Claude" are engineering calls
under the first tenet; the owner can overrule them.

| # | Alternative | What it offered | Why not taken | Decided by |
|---|---|---|---|---|
| 1 | Keep the browser game and restructure it in place | No rewrite; runs from a link on Android | No test runner, no windowless runs, no files to write metrics to, and a different toolchain from the owner's other game | Owner |
| 2 | A faithful port to Godot | Keeps the existing campaign and guns | Unseeded randomness leaves nothing exact to check a port against; nearly all the cost falls before the first decision; it reproduces a campaign nobody has finished | Owner |
| 3 | Windows and Android from the start | Touch and phone speed proven early | Android export, signing and device testing before there is a game to test | Owner |
| 4 | Build planets first and prove modes inside them | Something like a real mission sooner | A fault in a basic mechanic is found after content is built on it | Owner |
| 5 | All four modes specified and built in one document | One place to look | The ring and behind-the-ship modes have no reference code; a file list for them now is a guess a later session would treat as a decision | Owner: each mode is its own phase |
| 6 | Keep the Galaga-style formation stages | They exist | A fifth kind of stage to carry through every mode and form; the top-down mode replaces them | Owner |
| 7 | R-Type as the side-view model | Terrain and hazards | Terrain collisions and memorized routes are a different game from an open-sky shooter; U.N. Squadron and Carrier Air Wing are the models | Owner |
| 8 | On-foot stages, first-person exploring, a generational RPG, squadron management, a pilots' lounge | Variety | Each is a separate game with its own controls, art scale and balance | Owner |
| 9 | Three story missions and one boss per planet (the brief) | Fewer bosses to design | The fly-in from space to the base was split oddly, and the ring and behind-the-ship modes had no natural place | Owner |
| 10 | One mission per planet in four parts with no landing between (an earlier draft) | One long sortie | A failure cost the whole planet's mission; shields and state had to be handed between modes in flight; one payout per planet | Owner: four separate missions |
| 11 | Bosses in the ring and behind-the-ship modes | Every mode a complete stage | Two more boss designs in the two modes with no reference | Owner |
| 12 | The 424 x 240 widescreen field | More room to see ahead in side-view | Not the SNES's screen | Owner |
| 13 | A tall screen for some modes, turning the phone | The arcade shape for top-down and ring | Two screen shapes double the HUD, backdrop and sign-off work; a PC, Chromebook and gamepad cannot turn | Owner |
| 14 | 256 x 224 stretched to a 4:3 picture | The shape a television gave it | Pixels stop being square, so whole-number scaling blurs | Owner |
| 15 | Silencing built into the first modes | The theme's mechanic present from the start | It would be built before it is redesigned, and designed before the new ship has been flown | Owner: after the Planet 1 milestone |
| 16 | No special weapon until after the milestone | Less to tune | A shooter of this kind is judged with its panic button | Owner: one simple special |
| 17 | One gun per form at the milestone | Half the gun work | The hangar would have nothing to choose | Owner: two per form, the CHIMERA's own three plus a second each chosen in Phase E |
| 34 | Phases B to G specified file by file in this document | Everything decided up front | Two reviews found those parts wrong wherever they were written without reading the browser-game code they depend on | Claude: a phase plan at the start of each phase |
| 35 | Bot pass marks as a gate (clear 16 of 20, fail 15 of 20 at zero shields) | A number to pass | They measure the bot as much as the stage, and would fail whenever the bot is improved | Claude: gate on the extremes, report the rest |
| 18 | New Blender ships before the first sign-off, or the old sprites with no test | Either a new look or no delay | Weeks of art with an uncertain result, or no evidence for the route | Owner: a small test first |
| 19 | Retro Diffusion for most art | Pixel art from a prompt | Every picture costs money | Owner: only if the test picks it, RD Lite first |
| 20 | Music after the first two modes, or the old songs as stand-ins | An earlier first build | A mode would be judged in silence or on sound that is being replaced | Owner: sound tool and Acen skill first |
| 21 | The Last Shogunate's music styles | Two working skills exist | A different sound from this game's | Owner |
| 22 | A hard limit of three revise rounds per mode | Forces a decision | A nearly right mode could be dropped over a number | Owner: a check-in page after three rounds |
| 23 | Shop and star map in the Planet 1 milestone | The whole loop early | One planet and one hull leave nothing to buy and nowhere to go | Owner |
| 24 | Tag the browser game without merging or pushing it | `main` untouched | `main` would show an older game than the reference | Owner: merge and push first |
| 25 | A new repository | A clean history | The reference game and its history would live elsewhere | Owner |
| 26 | Copying The Last Shogunate's tools and journal | Less to write | They are tied to that game's systems throughout; the installer does not export; the page builder has nothing generic | Owner: reference only |
| 27 | Ordinary Godot scenes, one script per enemy and bullet | The usual Godot way | Play rules would live in node scripts tied to drawing, and an identical replay could not be guaranteed | Claude |
| 28 | Separate play rules per mode | Each mode built without thinking of the others | Guns, bullets and enemies written up to four times, as the browser game began to | Claude |
| 29 | The play journal as the replay check | One record of play | A journal carries the clock time and may drop lines when busy, so it never repeats exactly | Claude |
| 30 | Godot's built-in random generator | Nothing to write | A stored replay would depend on the engine keeping its sequence across upgrades; ten lines of our own remove the question | Claude |
| 31 | Whole-number positions | Identical results on any machine | Harder path arithmetic for a promise not needed on Windows alone | Claude |
| 32 | A sorted first pass in the collision code from the start | Headroom | Unmeasured; added only if the budget test fails | Claude |
| 33 | Rough versions of the ring and behind-the-ship modes built early and thrown away | A misfit with the shared code found early | The owner works one mode at a time, each kept; those two modes are their own phases | Owner |

## Risks and Mitigations

| Risk | What happens | Mitigation |
|---|---|---|
| The shared play space does not suit the ring or behind-the-ship mode | Section 4 changes after two modes are signed off | Those modes' documents say what they change; bot-made recordings are re-made in one command; the owner sees the first two modes again only if their play changed |
| Blender cannot reach the look at sprite size | The art route moves to the existing sprites or Retro Diffusion | The Phase C test, before any art pipeline is built |
| The sound tool does not sound good enough | Songs and effects are delayed, and with them the first sign-off | It follows the browser game's known instrument model; the first page is a small one, of effects and one song |
| A mode approved alone fails inside a mission | It returns for revision | Approvals are provisional until played in an Earth mission |
| GDScript is too slow for the bullet counts | Stages feel slow or need fewer bullets | The budget test in Phase D, before any stage is designed around a count |
| A long road before the owner plays anything | Faults in the basics are found late | A ship flying on screen at the end of Phase D, shown to the owner as a first look, not a sign-off |
| Paid art overspends | Money lost on takes not used | Cost and balance stated on the page before every request; RD Lite first |
| A phase plan repeats this design's mistake | Details written without reading the code they rest on | The plan is written by the session that builds the phase, after reading the files; the phase's exit check in this document does not change without the owner |
| A Godot upgrade changes arithmetic | Stored recordings stop matching | An upgrade is its own commit, containing only re-made recordings |
| A stage that cannot be won | The owner or the bot is stuck | The data check in section 7; the bot test fails when no seed clears |
| Security and privacy | None expected | Offline, single player, no network; the journal writes no names and no file paths |

## Non-Functional Requirements

*   **Performance.** Caps on live player bullets (100), enemy bullets (200) and targets (40), enforced by
    the pools and tested.
*   **Repeatability.** Any use of Godot's clock, physics engine, global random functions, input or node
    classes inside the simulation folder is a fault; a test scans for them.
*   **Rollback.** The browser game stays runnable in `legacy/` and on `main` until the owner replaces it.

## Additional Resources

*   [The brainstorm brief](./chimera-wing-godot-restart.md), partly superseded; this document holds where they
    differ.
*   The review reports of 2026-12-02, moved to `docs/designs/review-2026-12-02/` in Phase A.
*   The browser game: `CLAUDE.md`, `FUTURE.md`, `README.md`, `js/` (moved to `legacy/` in Phase A).
*   The Last Shogunate, in the folder beside this one, as a guide: `CLAUDE.md`, `docs/process.md`,
    `tools/test_fast.py`, `scripts/autoload/play_journal.gd`, `tools/art/blender_building.py` (how Blender is
    found), `tools/music_audition/sdsp.py` (an offline renderer of the same instrument model).

## Future Improvements

*   Android phones, tablets and Chromebooks after a release candidate: touch controls in the side bars, an
    "export play log" action, both processor types in the build.
*   A tall screen for the top-down and ring modes on a phone held upright, if phone playtests ask for it.
*   Hard mode, derived from Normal once Normal is approved.
*   A wider side-view field with the ship held in the left third, if the side-view sign-off reports cramped
    play.
*   Automatic fault flags in the journal: no progress for a set time, the same mission failed several times.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

Phases run in order; each ends with its exit check. **Phase A is specified file by file and is to be built as
written.** For Phases B to G this document fixes the goal, the exit check and the rules, and gives starting
notes. The session that builds a phase first reads the files named under "Read first", then writes the phase
plan, `docs/designs/phase-<letter>.md`: its file list, its data formats in full, and its tests. A phase plan
may change the starting notes. It may not change a phase's goal, its exit check, or anything in the Technical
Plan, without saying so to the owner.

Every file is written new. Where a row names a guide, that file in The Last Shogunate is read for its
approach only. Paths are from the repository root. PowerShell forms of every command go in `README.md`.

**A rule for every mode and boss:** before a stage is planned, the session reads the matching sections of
`docs/research/shooters.md` and names, on the stage's plan page, which ideas from which games it uses. Where
the notes do not cover the model game, the session researches it first and adds a section.

**Tools assumed on the owner's PC:** Godot 4.7 with its Windows export templates, Python 3 with `numpy` and
`Pillow`, `ffmpeg`, Blender. Phase A checks each and reports what is missing. Python tool tests use the
standard `unittest`.

### Phase A: Close out the browser game; project; documents; approval pages

Exit check:

1.  `legacy/index.html` still runs the browser game.
2.  The empty Godot project opens at 256 x 224 and shows a blank screen.
3.  `tools/test.sh` ends `RESULT: PASS`.
4.  `CLAUDE.md` is under 200 lines and names every command, and `test/tools/test_readme.py` passes.
5.  A sample approval page builds, and the owner has seen the roadmap page of step 4 in the session prompt.
6.  `python tools/export_build.py` produces a build that starts.

| File | Action | What and why |
|---|---|---|
| (git) | Merge `major-gameplay-improvement` into `main` (a fast-forward); push both; tag `js-final`; create `develop` from it | The owner's decision on where the browser game ends. The session shows the commands and waits for the owner's go-ahead, because this publishes unpushed commits. |
| `docs/designs/` (this document, the brief, the playtest notes) | Commit on `develop` | They are untracked until then. |
| `index.html`, `js/` (28 files), `README.md`, `CLAUDE.md`, `FUTURE.md` | Move to `legacy/` | Keeps the browser game runnable and apart. `index.html` loads its scripts by relative path, so moving both together breaks nothing. |
| `legacy/.gdignore` | Create | Stops Godot importing the legacy folder. |
| `concepts_brief.md` | Delete | Its content is `docs/designs/chimera-wing-godot-restart.md`. |
| `consolidated_review_report.md`, `zoom_out_report.md`, `comprehension_report.md`, `critic_report.md`, `intermediate_zoom_out_report.md`, `implementation_readiness_report.md`, `second_review_report.md` | Move to `docs/designs/review-2026-12/` | The record of the two reviews, out of the root. |
| `project.godot` | Create | `display/window/size/viewport_width` 256, `viewport_height` 224, `window_width_override` 1024, `window_height_override` 896; `display/window/stretch/mode` "viewport", `aspect` "keep", `scale_mode` "integer"; `rendering/textures/canvas_textures/default_texture_filter` 0 (nearest); `rendering/2d/snap/snap_2d_transforms_to_pixel` and `snap_2d_vertices_to_pixel` true; `rendering/renderer/rendering_method` and `rendering_method.mobile` "gl_compatibility"; `physics/common/physics_ticks_per_second` 60; `physics/common/physics_interpolation` false; `editor/export/convert_text_resources_to_binary` false (4.7 exports lose string lists with it on); `importer_defaults/texture` with `compress/mode` 0 and `mipmaps/generate` false; `editor_plugins/enabled` listing GUT; autoloads `Settings`, `InputSetup`, `PlayJournal`; main scene `scenes/main.tscn`. |
| `export_presets.cfg` | Create | One preset named "Windows", platform "Windows Desktop", export path `export/windows/ChimeraWing.exe`, the data pack embedded in the program; include filter `data/*.json, data/*/*.json`; exclude filter `test/*, addons/gut/*, docs/*, tools/*, legacy/*, play/*`. |
| `.gitignore` | Modify | Adds `.godot/`, `export/`, `play/build/`, `/metrics/`, `tools/out/*` (keeping its `.gdignore`), `__pycache__/`, `data/play/build.json`. |
| `export/.gdignore`, `play/build/.gdignore`, `tools/out/.gdignore` | Create | Godot never imports builds or tool output. |
| `.gitattributes` | Create | LF for scripts and data; CRLF for `.cmd`. |
| `addons/gut/` | Add GUT 9.7.1, from its release on GitHub | The test runner. |
| `.gutconfig.json` | Create | Tests under `res://test/`, files named `test_*.gd`, exit when done, run `test/fixtures/clean_slate.gd` first. |
| `scripts/autoload/settings.gd`, `input_setup.gd`, `play_journal.gd` | Create as stubs | Empty scripts so the project loads; filled in Phase D. |
| `scenes/main.tscn`, `scripts/run/main.gd` | Create | Boot scene: a blank screen for now. |
| `test/fixtures/clean_slate.gd` | Create | Does nothing yet; from Phase D it turns the journal off and resets settings before a test run. |
| `test/unit/test_pack_settings.gd` | Create | Asserts each project setting above by key. |
| `test/unit/test_suite_health.gd` | Create | Fails if any file under `test/` named `test_*.gd` does not parse. No minimum count. |
| `tools/godot.sh`, `tools/godot.cmd` | Create | Find and run the Godot 4.7 console program (guide: the same files there). |
| `tools/test_fast.py` | Create | Runs GUT on the test folders given and the Python tool tests under `test/tools/`, one run at a time, with a 10-minute deadline; prints `RESULT: PASS`, `FAIL` or `HUNG`. `--changed` maps changed paths to test folders: `scripts/sim/` and `data/` to `test/unit` and `test/integration`; `scripts/view/` and `scenes/` to `test/integration`; `tools/` to `test/tools`. `--full` runs every test folder that exists, and `test/bots` under a 30-minute deadline of its own. Guide: the same file there, for its one-run-at-a-time and deadline handling only. |
| `tools/test.sh`, `tools/test.cmd` | Create | Call `test_fast.py --full`. |
| `data/play/journal_version.json` | Create | `{ "version": 1 }`. The one place the journal's version is kept; the build stamp and, from Phase D, the game read it. |
| `tools/build_stamp.py` | Create | Writes `data/play/build.json`: commit, date, branch, journal version, and a hash of every file under `data/` except `data/play/build.json`. |
| `tools/export_build.py` | Create | Creates `export/windows/` if absent, runs the build stamp, then `godot --headless --path . --export-release "Windows"`, then copies `export/windows/` to `play/build/`. Fails with a clear message if the export templates are missing or the game is running. |
| `play.cmd` | Create | `play.cmd` runs the project from source; `play.cmd <stage id>` starts one stage (from Phase D). |
| `Play Chimera Wing.cmd` | Create | Runs the last exported build in `play/build/`. |
| `tools/review/build_page.py`, `tools/review/page.html` | Create | The approval-page builder. Input: a JSON file with `title`, `intro`, and `cards`, each with `id`, `heading`, `text`, and one of `images` (shown at x1 and x4), `audio`, or `table`, plus `choices`. Output: one self-contained HTML file under `tools/out/pages/<name>/`. Publishing and recording the choice are in section 12. |
| `tools/art/registry.py`, `data/art/registry.json` | Create | The registry starts empty. The tool lists registered assets and their status. Its `--stage` check is added in Phase D with the rule that maps ids to files. |
| `CLAUDE.md`, `docs/process.md`, `docs/roadmap.md`, `docs/decisions.md`, `docs/rules.md`, `docs/tech-design.md`, `docs/GDD.md`, `CHANGELOG.md`, `README.md` | Create | As in section 14. `docs/decisions.md` starts with every owner decision in this document and the brief. In `docs/roadmap.md`, Claude proposes where each idea in `legacy/FUTURE.md` and `docs/designs/playtest-notes-2026-10.md` stands; the owner confirms the list on an approval page. |
| `Playtest Notes.md` | Create | Where the owner writes notes on a build of the new game; re-read whole every round. |
| `docs/research/shooters.md` | Create | As in section 14: the sources and idea catalog from `legacy/FUTURE.md`, with the owner's keep and drop decisions from its M5 interview and Later list. |
| `docs/art-audio.md` | Create | As in section 14, from `legacy/CLAUDE.md`'s conventions and the owner's standing direction. |
| `test/tools/test_readme.py` | Create | Every tool under `tools/` and every `.cmd` is named in `README.md`. |
| `test/tools/test_build_page.py`, `test/tools/test_art_registry.py` | Create | A sample description builds a page with each card kind; the registry lists and reports status correctly. |

### Phase B: Sound

*   **Goal.** An offline tool that produces the game's sound effects and songs as audio files, sounding like
    the browser game; the Acen skill; the first effects and songs chosen by the owner.
*   **Exit check.** The owner has chosen, on approval pages, the sound effects for the first stages and one
    song each for the top-down and side-view stages; the chosen files are in `assets/audio/` and marked
    approved; a fixed short song renders to the same samples twice.
*   **Read first.** `legacy/js/audio.js` whole. As a guide only: `tools/music_audition/sdsp.py` in The Last
    Shogunate, which differs from the browser engine in its echo, its drum letters and in playing at constant
    pitch.
*   **Starting notes.**
    *   The phase plan lists what the tool must reproduce from `audio.js`: the 27 instruments and how each is
        built; the sample encoder; a voice's slide, bend, vibrato and swell; the envelope; the echo and its
        settings per song; the output filter and what stands in for the browser's compressor; the drum kit
        letters.
    *   Song data is the flattened form the browser game's `arrange` produces (tracks of notes with their
        instrument, volume, pan and options), not the functions that build it.
    *   Wherever the browser engine uses a random number, the tool uses a fixed seed, so a render repeats.
    *   The browser game has 26 effects under its own names, three shot sounds shared by all guns, and short
        one-shot songs for clear and fail. The plan maps each sound the first stages need to one of these or
        marks it new.
    *   Likely files: `tools/audio/instruments.py`, `tools/audio/render.py`, `data/audio/sfx.json`,
        `data/audio/songs/`, `.claude/skills/acen-songs/SKILL.md`, `tools/review/build_songs.py`,
        `assets/audio/`, `test/tools/test_render.py`.
    *   The first page is small: a handful of effects and one song, each beside a capture of the browser
        game's own sound, so the owner can judge the tool before more is made.

### Phase C: The art test

*   **Goal.** Choose the art route for ships and enemies by a small test, and bring the starting art across.
*   **Exit check.** The owner has picked, on one page, between the CHIMERA Fighter from Blender, the existing
    sprite and a Retro Diffusion take, and has approved or rejected the font; both are recorded.
*   **Read first.** `legacy/js/sprites.js`, `legacy/js/snes.js`, `legacy/js/nes.js`.
*   **Starting notes.**
    *   The CHIMERA is `SPR.hulls[0]`: `.top.normal[form]`, `.top.bankR[form][frame]`, `.top.bankL[form][frame]`
        and `.side.normal[form]`. Enemies are `SPR.enemy.<type>.normal[frame]` and `.side.normal[frame]`. Every
        sprite has a one-pixel outline margin.
    *   The font is drawn out with the browser game's `NES.text`, one character per cell, in one named color.
    *   The page shows each take at x1 and x4. With no Godot stage yet, takes are pasted into a screenshot of
        the browser game.
    *   The Retro Diffusion take: the page first shows the estimated cost and the balance and asks; the take
        is made and added only after the owner agrees. The key is read from an environment variable named in
        the plan, never from a file in the repository.
    *   The converter's ramp rule is fixed in the plan: how the picture's main colors are found and how many
        ramps a sprite may have.
    *   Likely files: `tools/legacy_export/export.js`, `tools/legacy_export/import.py`,
        `tools/art/snes_convert.py`, `tools/art/blender_find.py`, `tools/art/blender_chimera_test.py`,
        `tools/art/rd.py`, `tools/review/build_art_takes.py`, `assets/placeholder/`,
        `test/tools/test_snes_convert.py`.

### Phase D: Simulation core, with a ship on screen

*   **Goal.** The simulation, input, recording, journal and bots of the Technical Plan, proven on the smallest
    possible stage, with the owner able to see it.
*   **Exit check.** A fixture stage with one enemy type runs from a bot-made recording with no window and
    reproduces its stored event list; the same run with the drawing attached gives the same list; the purity
    test passes; `Play Chimera Wing.cmd` starts a build showing a ship that flies, fires one gun and destroys
    the enemy. That build goes to the owner as a first look, not a sign-off.
*   **Read first.** `legacy/js/game.js` (the `FORMS` and `ENEMY` tables, the player and collision code),
    `legacy/js/weapons.js` (the twin cannon's firing code).
*   **Starting notes.**
    *   The plan fixes every data format this phase loads, each with a full example: hull, form roles, guns,
        enemies, paths (naming the curve), firing patterns (defining each bullet kind), stage, recording, and
        the event list with each event's fields in order.
    *   It fixes the rule that maps an id in a data file to a picture or sound file, and adds the registry's
        `--stage` check.
    *   The hull, role and gun files are created here with the Fighter and the twin cannon only; Phase E
        completes them.
    *   A stage's song and backdrop are optional, so the fixture stage needs neither.
    *   The exported build starts the fixture stage until Phase F adds the stage list.
    *   F9 saves a recording to `tools/out/recordings/`.
    *   Starting numbers come from the browser game, scaled from its 424-wide field to 256: form speeds 2.4,
        1.8 and 1.3; hit-box half sizes 4, 5 and 6.
    *   Likely folders: `scripts/sim/`, `scripts/sim/modes/`, `scripts/view/`, `scripts/run/`, `scripts/input/`,
        `scripts/bot/`, `scripts/logic/`, `scenes/stage/`, `tools/bot_run.gd`, `tools/make_replays.py`,
        `data/ship/`, `data/enemies/`, `data/stages/`, `test/unit/` (one file per simulation script),
        `test/integration/`, `test/replays/`.

A sketch of the formats, for the plan to complete and correct:

```text
data/ship/hulls.json       { "chimera": { "shields": 3, "invulnerable_ticks": 90,
                               "guns": { "fighter": ["twin"], "guardian": ["spread"], "battloid": ["laser"] } } }
                           "shields": 3 means the fourth hit fails the mission.
data/ship/form_roles.json  { "fighter": { "top_down": { "speed": 2.4, "hit": [4, 5], "job": "..." }, "side": { } } }
data/ship/guns.json        { "twin": { "form": "fighter", "top_down": { "every": 9, "cap": 5, "bullets": [ ] } } }
data/enemies/enemies.json  { "fighter": { "hp": 2, "hit": [6, 6], "points": 100, "ammo": 3, "layer": "air" } }
data/stages/<id>.json      { "mode": "top_down", "target_ticks": 16200, "caps": { "player": 100, "enemy": 200, "targets": 40 },
                             "timeline": [ { "t": 120, "spawn": "fighter", "count": 4, "gap": 20, "path": "...", "pattern": "..." } ],
                             "ends": "all_spawned_gone" }
test/replays/<name>.rec    journal 1 / seed 1 / stage fixture_min / ship chimera fighter 3 / then one two-digit hex number per tick
test/replays/<name>.events 120 spawn fighter 280 200
                           180 state 2647435461 128 40 2 0 4
```

### Phase E: The ship

*   **Goal.** All three forms, a second gun for each chosen by the owner, and the special.
*   **Exit check.** The owner has picked the second gun for each form and settled the special on a page; all
    three forms, all six guns and the special work in the fixture stage; unit tests pass.
*   **Read first.** `legacy/js/weapons.js` (`GUNS` and `fireWeapon`), `legacy/js/pilots.js` (`HULLS`),
    `legacy/js/specials.js`.
*   **Starting notes.**
    *   The CHIMERA's own guns there are `twin`, `spread` and `laser`. The plan lists every gun the browser
        game has for each form with what it does, and proposes a second for each.
    *   The browser game's gun table holds only a cooldown and a cap per gun; damage, speed and shape are in
        the firing code, which is where each number is read from.
    *   The plan fixes the gun format's fields for each bullet behavior in use (spread, wave, blast, homing,
        beam) and what "armored" means for the Battloid.
    *   The owner's page shows the role table, the guns and the special with starting numbers.

### Phase F: Top-down mode

*   **Goal.** A 1942 and 1943-style top-down stage with the HUD and a simple boss, signed off.
*   **Exit check.** The owner has approved the stage's plan page; the sign-off list of section 12 is met; the
    owner's outcome is recorded.
*   **Read first.** `docs/research/shooters.md`, adding a section on 1943; `legacy/js/traffic.js`,
    `legacy/js/capital.js` and `legacy/js/bosses.js` for how the browser game's waves and boss programs work.
*   **Starting notes.**
    *   The stage runs 4 to 5 minutes with its boss. The simple boss is two guns and a core; Earth's real
        battleship has its own document.
    *   The plan defines the boss format, the boss fire steps, and the HUD's layout (score and boss bar on a
        top row; shields, the three forms and the special on a bottom row; pause, FAILED and CLEAR panels).
    *   This phase adds the stage list the owner starts stages from, with the gun switches; the sign-off page
        builder and the frame-capture tool; the stage shortcuts; and the journal reader, the playtest report
        page and its skill.
    *   Ship, enemy and boss art are made by the route picked in Phase C. Effects are made in Blender.

### Phase G: Side-view mode

*   **Goal.** A U.N. Squadron and Carrier Air Wing-style side-view stage with a simple ground boss, signed off.
    *Since 2026-12-05:* Earth's planet mission, 4 to 5 minutes, ending in the HISTONE BUNKER, signed off.
*   **Exit check.** As Phase F, for the side-view stage. *Since 2026-12-05:* and the mission measures 4 to 5
    minutes with its boss.
*   **Read first.** `docs/research/shooters.md`; `legacy/js/side.js` and `legacy/js/bosses.js`.
*   **Starting notes.**
    *   The Guardian's guns fire forward and down. The simple boss is a short ground base; the HISTONE BUNKER
        has its own document.
    *   The plan fixes how the stage scrolls, where ground targets stand, and how each of the six guns behaves
        in side-view.

### Kept current in every phase

`CHANGELOG.md`, `docs/roadmap.md`, `README.md`, `docs/tech-design.md`, `docs/decisions.md`,
`docs/research/shooters.md`, `data/art/registry.json`.

### Verification Plan

*   **Build**: `python tools/export_build.py`. The build must start; from Phase D it must write a `start` line
    to the journal.
*   **Tests**: `python tools/test_fast.py --changed` after every change to play rules or data;
    `tools/test.sh` before every push of `develop`. Both must end `RESULT: PASS`.
*   **Checks without running the game**: static typing in every script; the purity test; the suite-health
    test; the project-settings test; the tool tests.
*   **Coverage**: every script under `scripts/sim/` has a unit test file; every stage has a bot-made
    recording; every tool the owner runs has a tool test.
*   **Bots**: `tools/godot.sh --headless -s tools/bot_run.gd -- <stage> --bot policy --seeds 20` for the
    numbers on a sign-off page.
*   **Owner sign-off**: for each mode, the plan page before building; then the sign-off page, a Windows
    build, the stage's shortcut as a full path, and a "what to try" list; the outcome recorded in
    `docs/decisions.md` and `docs/roadmap.md`.

--------------------------------------------------------------------------------

*Drafted with EGM*
