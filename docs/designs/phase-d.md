# Phase D plan: the simulation core, with a ship on screen

Written 2026-12-04, before building, after reading the design's Phase D section, `docs/tech-design.md` sections
3 to 11, `legacy/js/game.js` (the `FORMS` and `ENEMY` tables, `updatePlayer`, `hitPlayer`, `collide`) and
`legacy/js/weapons.js` (the twin cannon). The goal and the exit check are the design's and are not changed:

- **Goal.** The simulation, input, recording, journal and bots of the Technical Plan, proven on the smallest
  possible stage, with the owner able to see it.
- **Exit check.** A fixture stage with one enemy type runs from a bot-made recording with no window and
  reproduces its stored event list; the same run with the drawing attached gives the same list; the purity test
  passes; `Play Chimera Wing.cmd` starts a build showing a ship that flies, fires one gun and destroys the enemy.
  That build goes to the owner as a first look, not a sign-off.

Nothing here is a creative call. Shots, explosions and the backdrop have no art yet, so they are drawn by code
as plain blocks and dots until their phases make them; the ship and the enemy use the placeholder sprites.

## 1. What the browser game does, and what is kept

| Browser game | Here |
|---|---|
| `FORMS`: speed 2.4, 1.8, 1.3; hit 4, 5, 6 (a box of `hit` across and `hit + 1` along) | The Fighter only: speed 2.4, hit `[4, 5]`. The design's starting numbers; Phase E adds the other forms |
| Stick: one step per axis, no slowing on a diagonal | Kept: a diagonal is faster, as on a D-pad of that era. One number less to tune |
| Twin cannon: every 9 ticks, a pair at 3 pixels either side and 6 ahead, speed 6; it fires only while fewer than 5 of its bullets are live | Kept exactly, as data |
| A MiG: hp 1 with half-damage shots ("two hits"), hit 9 on a 424-wide field | `fighter`: hp 2 against damage 1 (whole numbers), hit `[6, 6]` (the design's sketch; the sprite is 23 x 19) |
| A hit: 60 ticks of invulnerability at the start, 90 after a hit; an enemy that rams the ship is destroyed and the ship is hit | 90 after a hit, none at the start; ramming kept |
| Enemy fire budget (`ammo`) | Kept: each bullet spends one |
| `Math.random` everywhere | The one play random source |

## 2. The simulation (`scripts/sim/`, no nodes)

One object, `Simulation`, built from data dictionaries, a seed and a random source. `step(input)` advances one
tick; after the stage has ended it does nothing. It never reads a file, the clock, `Input` or a node.

**One tick, in this order:**

1. The tick number goes up by one. The stage's timeline spawns what is due (`spawn`).
2. The ship: invulnerability counts down; the input's opposite directions cancel; a fresh press of transform
   changes form if the hull has another (`form`); the ship moves and is held inside the field; the gun fires if
   fire is held, its wait is over and fewer than `cap` of its bullets are live.
3. Every target moves along its path, then fires if its pattern says so and it has ammo. A target that has left
   the field by more than 16 pixels is removed.
4. Every bullet moves; one that has left the field by more than 8 pixels is removed.
5. Hits, in pool order: each player bullet against each target (first target hit; the bullet ends; a target at
   0 hp is destroyed: `kill`). Then, unless the ship is invulnerable: each enemy bullet against the ship (the
   bullet ends; `hit`), then each target's body against the ship (the target is destroyed without a `kill`
   credit to a gun: `kill <type> ram`; `hit`). One hit a tick at most.
6. The end: a hit at zero shields ends the stage `failed`; otherwise the stage's `ends` rule is checked
   (`all_spawned_gone`: every timeline entry has spawned everything and no target is live): `cleared`.
7. On every 60th tick a `state` line; on every 900th a `sum` line.

Two boxes overlap when their centers are closer than the sum of their half sizes on both axes (strictly).

**Files**

| File | Holds |
|---|---|
| `sim_rng.gd` | xorshift32 (13, 17, 5); `below(n)`, `chance(p)` |
| `sim_input.gd` | The input byte's bits; cancelling opposites; a fresh press |
| `sim_events.gd` | The ordered event list; each event's field names; the text form |
| `sim_pool.gd` | A pool with a cap that refuses a new item when full |
| `sim_bullet.gd`, `sim_target.gd`, `sim_ship.gd` | State of one bullet, one target, the ship |
| `sim_collide.gd` | The box test |
| `sim_path.gd` | Where a path puts a target at a given age |
| `sim_pattern.gd` | When a pattern fires and what each bullet kind does |
| `sim_stage.gd` | The timeline: what spawns on a tick, and the end rule |
| `sim_data.gd` | The data dictionaries a simulation is built from, and every fault in them as a sentence |
| `modes/top_down.gd` | The top-down rule set: field, ship start and bounds, the stick |
| `simulation.gd` | The tick above |

## 3. Data formats

Pairs are (across, forward) in top-down. Every count is a whole number.

`data/ship/hulls.json`: a hull's shields (the number of hits it survives; one more fails the mission), its
invulnerable ticks after a hit, and its guns by form. The first gun of a form is the one flown until the hangar
exists. Phase D has the Fighter only.

```json
{ "chimera": { "shields": 3, "invulnerable_ticks": 90, "guns": { "fighter": ["twin"] } } }
```

`data/ship/form_roles.json`: by form, by mode: speed in pixels a tick, hit box half sizes, and the role in words.

```json
{ "fighter": { "top_down": { "speed": 2.4, "hit": [4, 5], "job": "Fast, small target, strong forward-only gun" } } }
```

`data/ship/guns.json`: a gun belongs to one form and has a block per mode: `every` (ticks between volleys), `cap`
(it fires only while fewer than this many of its bullets are live), and the bullets of one volley, each with
where it starts from the ship, its velocity, its damage and its hit box.

```json
{ "twin": { "form": "fighter", "top_down": { "every": 9, "cap": 5, "bullets": [
    { "from": [-3, 6], "velocity": [0, 6], "damage": 1, "hit": [1, 3] },
    { "from": [3, 6], "velocity": [0, 6], "damage": 1, "hit": [1, 3] } ] } } }
```

`data/enemies/enemies.json`: `layer` is `air` or `ground` (ground matters from Phase F).

```json
{ "fighter": { "hp": 2, "hit": [6, 6], "points": 100, "ammo": 3, "layer": "air" } }
```

`data/enemies/paths.json`: a path names its curve. A target's position is where it spawned plus the curve's value
at its age in ticks. Curves: `line` (`velocity` times age) and `sine` (`line`, plus `sway[0]` pixels across times
the sine of a full turn every `sway[1]` ticks).

```json
{ "sway_down": { "curve": "sine", "velocity": [0, -1], "sway": [24, 120] } }
```

`data/enemies/patterns.json`: `kinds` defines each enemy bullet kind: its hit box and its `flight` (`aimed`: at
the moment of firing, toward where the ship is, then straight; `straight`: back down the field). A pattern fires
first at an age drawn from `first` (a range, both ends included, from the play random source), then every `every`
ticks, one volley of `bullets`, each a kind and a speed. Each bullet spends one ammo.

```json
{ "kinds": { "aim": { "hit": [2, 2], "flight": "aimed" }, "straight": { "hit": [2, 2], "flight": "straight" } },
  "patterns": { "aimed_single": { "first": [40, 80], "every": 70, "bullets": [ { "kind": "aim", "speed": 1.6 } ] } } }
```

`data/stages/<id>.json`: a timeline entry spawns `count` of one enemy, one every `gap` ticks from tick `t`, the
first at `at` and each next one `step` further. `song` and `backdrop` are optional ids.

```json
{ "mode": "top_down", "target_ticks": 1500, "caps": { "player": 100, "enemy": 200, "targets": 40 },
  "timeline": [ { "t": 120, "spawn": "fighter", "count": 4, "gap": 24, "at": [56, 236], "step": [48, 0],
                  "path": "sway_down", "pattern": "aimed_single" } ],
  "ends": "all_spawned_gone" }
```

**A recording**, `test/replays/<name>.rec`: four header lines, then one two-digit hex input byte per tick.

```text
journal 1
seed 1
stage fixture_min
ship chimera fighter 3
00
11
```

**The event list**, `test/replays/<name>.events`: one line per event, `<tick> <name> <fields>`, separated by
single spaces. Fields are whole numbers or ids. Positions are rounded to the nearest pixel, halves away from zero.

| Event | Fields, in order |
|---|---|
| `stage_start` | stage id, mode, seed, hull, the Fighter's gun, the Guardian's, the Battloid's (`-` for none), shields |
| `spawn` | enemy type, across, forward |
| `form` | the form changed to |
| `hit` | what hit the ship (a bullet kind or an enemy type), the ship's form, shields left |
| `kill` | enemy type, the gun that did it (`ram` when the ship was rammed) |
| `state` | the random source's state, the ship's across, forward, live player bullets, enemy bullets, targets |
| `sum` | ticks as Fighter, as Guardian, as Battloid, shots fired, kills, hits taken, most bullets live at once |
| `stage_end` | `cleared` or `failed`, ticks, hits taken, kills, enemies spawned |

`special` and `boss` arrive with their phases. The journal adds `start`, `quit` and `flag`, which are never in
the event list.

## 4. Which picture or sound an id means: `data/art/asset_map.json`

One table, read by the game (`scripts/logic/asset_map.gd`) and by the registry tool, so there is one rule. A
path changes here when a placeholder is replaced, and nowhere else.

```json
{ "ship": { "chimera": { "fighter": { "top_down": {
      "level": "assets/placeholder/ships/chimera_fighter_top.png",
      "bank_left": ["...bank_l1.png", "...bank_l2.png"], "bank_right": ["...bank_r1.png", "...bank_r2.png"] } } } },
  "enemy": { "fighter": { "top_down": ["...fighter_top_0.png", "...fighter_top_1.png"] } },
  "font": "data/art/font.json",
  "gun_sound": { "twin": "assets/audio/sfx/shoot.wav" },
  "event_sound": { "kill": "assets/audio/sfx/explode.wav", "hit": "assets/audio/sfx/armor.wav",
                   "failed": "assets/audio/sfx/die.wav" },
  "song": {}, "backdrop": {} }
```

**What a stage loads:** the pictures of the hull in every form it has a gun for, in the stage's mode; the
pictures of every enemy type in its timeline, in that mode; the font sheet; the sound of every gun the hull
carries; every event sound; its song and backdrop if it names them.

`python tools/art/registry.py --stage <id>` lists those with their status and fails if one is missing from the
registry or from disk; with `--approved-only` (a sign-off) it also fails on any placeholder.

## 5. Around the simulation

| File | Holds |
|---|---|
| `scripts/logic/data_loader.gd` | Reads the data files into the dictionaries a simulation takes |
| `scripts/logic/recording.gd` | A recording as text, both ways |
| `scripts/logic/asset_map.gd` | Section 4 |
| `scripts/bot/replay_bot.gd`, `scripts/bot/policy_bot.gd` | Section 6 |
| `scripts/input/input_reader.gd` | The keyboard and pad as one input byte |
| `scripts/autoload/input_setup.gd` | Defines the actions: arrows and D-pad, Z or SNES B (fire), X or SNES A (special), C or Select, Enter or Start, F, F9; per-pad layouts from `data/input/pad_bindings.json` (the owner, 2026-12-04) |
| `scripts/autoload/settings.gd` | Where output goes (beside the program in a build, `tools/out/` from source), whether the journal is on, the looks random source's seed |
| `scripts/autoload/play_journal.gd` | The journal: a thread writes JSON lines, each with the clock time, the tick, the event's name and its named fields; `start`, `quit`, `flag` |
| `scripts/run/stage_runner.gd` | Owns one simulation. Each physics tick, unless paused: asks the input source for a byte, records it, steps, hands the new events to the drawing, the sound and the journal. F9 saves the recording |
| `scripts/view/stage_view.gd` | Draws the state: backdrop dots, targets, bullets, the ship (banking by the stick, blinking while invulnerable), bursts for kills. Reads, never writes |
| `scripts/view/bitmap_text.gd`, `scripts/view/hud.gd` | Text from the font sheet; shields, and PAUSE, CLEAR, FAILED |
| `scripts/view/sound_player.gd` | Plays the gun's sound when the ship fired and the event sounds |
| `scenes/stage/stage.tscn`, `scripts/run/main.gd` | The stage scene; the boot scene starts `fixture_min` (or `--stage <id>`), and fire starts it again after it ends |
| `tools/bot_run.gd` | With no window: flies a stage with a bot, writes the recording and the event list |
| `tools/make_replays.py` | Re-makes every stored recording with one command |

The journal is on from source and in a build whose stamp says any branch but `main`; off in tests and bot runs.

## 6. The bots

- **Replay bot:** gives the recording's byte for each tick, then zeros.
- **Policy bot:** sees the ship, the targets and the bullets, as a player does. Each tick, in order: if an enemy
  bullet or a target's body will touch the ship's box (grown by 3 pixels) within 30 ticks on its present course,
  step across away from it, toward the side with more room; otherwise line up across with the nearest target
  ahead; hold fire always; drift back to its home row. One tick in eight (its own random source) it repeats its
  last input, as a hand would. It changes form by the role table and uses the special at one shield once those
  exist (Phase E).

## 7. Tests

| Test | Holds |
|---|---|
| `test/unit/sim/test_<script>.gd`, one per simulation script | Each script's rules: the three known random numbers; opposite directions cancel; a full pool refuses; the box test's edges; each curve; a pattern's first shot and ammo; the timeline's spawns and the end rule; every data fault named; the tick's order (fire wait, cap, damage, kill, ram, hit, invulnerability, failure at the fourth hit, `state` every 60, `sum` every 900) |
| `test/unit/test_sim_purity.gd` | No script under `scripts/sim/` names `Input`, `OS`, `Time`, `Engine`, `FileAccess`, `DirAccess`, `ResourceLoader`, `load(`, `preload(`, `randi`, `randf`, `randomize`, `Node`, `get_tree`, a physics class or an autoload; each extends `RefCounted` |
| `test/unit/test_game_data.gd` | The shipped data has no faults; every id in the asset map is a real file; the fixture stage's asset list is exactly the expected one |
| `test/unit/test_recording.gd`, `test_asset_map.gd`, `test_bots.gd`, `test_bitmap_text.gd`, `test_play_journal.gd` | The recording format both ways; the stage's asset list; the replay bot and the policy bot's dodge and line-up; every HUD text is in the font and fits 32 characters; the journal writes named fields and is off in tests |
| `test/replays/test_replays.gd` | Each stored recording, run with no drawing, gives its stored event list exactly |
| `test/integration/test_stage_with_drawing.gd` | The same recordings run through the stage scene with the drawing attached give the same lists; the drawing leaves the simulation's state untouched |
| `test/bots/test_bot_fixture.gd` (full suite only) | Seeds 1 to 20: fails only if the bot clears none, or clears all 20 with shields at zero |
| `test/tools/test_art_registry.py`, `test_make_replays.py` | `--stage` lists the same files the game loads and fails on a missing one; `--approved-only` fails on a placeholder; the replay command's arguments |

The budget test of the Technical Plan (the tick under 2 ms with full pools, in the exported game) is run for a
mode's sign-off; Phase D has no sign-off and does not add it.

## 8. What this plan changes in the design's starting notes

- **Three stored recordings (seeds 1 to 3), not twenty.** The bot test already flies seeds 1 to 20 live on every
  full run; twenty stored files of the same stage would add review noise and nothing else.
- **`scripts/input/` and `scripts/logic/` hold what cannot be in the simulation** (reading the keyboard, reading
  files); the design named the folders and left their content open.
- **The asset rule is a table**, not a naming rule: a placeholder's path changes when it is approved.
- **A stage's caps, mode and timeline are as sketched; the ship's start is the mode's**, not the stage's.
- **`kill` names `ram`** when the ship's own body destroyed the enemy; the design's table had "gun or special".

## 9. Order of work

1. This plan. 2. The simulation and its unit tests. 3. Data, loader, recording, asset map, the registry's
`--stage`. 4. Bots, `bot_run.gd`, `make_replays.py`, the stored recordings, the replay test. 5. Runner, drawing,
HUD, sound, journal, input; the integration test. 6. The bot test. 7. The build, a look at it running, the
documents. 8. The full suite, push, stop for the owner.

## 10. Added while building

- `--bot` and `--capture <ticks>` on the boot scene (tech design D11), so a session can look at a stage itself.
- The design's starting speed is the browser game's number, not scaled to the narrower screen (tech design D4).
  It is used as written and is a question for the owner's first look.
- The stage sketch in the design had no place to say where a group spawns; `at` and `step` are that.
