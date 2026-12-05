# Phase F plan: the top-down mode

Written 2026-12-04, before building, after reading `Playtest Notes.md` (every note is answered; build 40C13CD has
none), the design's Phase F section, `docs/tech-design.md` sections 7, 8 and 12, `docs/designs/phase-d.md` and
`phase-e.md`, `docs/rules.md`, `docs/research/shooters.md` with its new 1943 section, and `legacy/js/traffic.js`,
`legacy/js/capital.js` and `legacy/js/bosses.js` (`PROGRAMS`, `runProgram`). The goal and the exit check are the
design's, unchanged:

- **Goal.** A 1942 and 1943-style top-down stage with the HUD and a simple boss, signed off.
- **Exit check.** The owner has approved the stage's plan page; the sign-off list of section 12 is met; the
  owner's outcome is recorded.

**The owner's calls in this phase:** the stage's plan (waves, boss, borrowed ideas, the five offered proposals);
every picture, effect and sound; the sign-off. Nothing of the stage itself is built before his answer to the plan
page. No new guns. Nothing here costs money unless a page says so first.

## 1. What the browser game does, and what is kept

| Browser game | Here |
|---|---|
| Traffic (`VTRAFFIC`): groups drawn at random by weight on a random clock, around Galaga squadrons | A written timeline: every group has its tick. No formation squadrons (the owner's rule). The group kinds are kept as ideas: a crossing pair, a V that breaks away, a gunship that dives in and levels out, snipers that park, a rear attack under a warning, the red line |
| A plane's flight is code per behavior (`cross`, `vee`, `park`, `climb`, `hold`) | Flight is data: one new curve, `legs` (section 2), covers all five |
| The heavy picks a random heading every 75 frames and leaves after 12 seconds | The heavy flies a written path and fires a written pattern. It lingers and leaves, as there; it is traffic, not a boss, so leaving is allowed |
| Fair-play gates: no new group over a plane cap or with 30 bullets in the air | Not needed: a written timeline is tuned once. The pools' caps still hold |
| Turret `PROGRAMS`: a cycle length and steps at fixed frames (`aim`, `fan`, `ring`, `side`), each part 8 frames after the one before, off the boss's own clock | Kept as the boss format's programs (section 4). Difficulty there shortened the cycle; here a boss has its own numbers |
| Capital ship: a hull several screens long flown in passes, a zoom and a turn between | Not here: that is Earth's real battleship (Phase I). The simple boss holds in the top band |
| Targets on a hull are hit only by position; the hull is scenery the ship flies over | Kept: boss parts do not ram the ship |
| Sealed parts are unhittable and silent until the rest are down | Kept as `waits_on`: a protected part cannot be hurt and does not fire |
| The boss is destroyed when every target is; then 150 frames of explosions | Kept: beaten when every part is destroyed; `dying_ticks` before the stage ends |

## 2. Additions to the stage formats (built with the stage, after the plan page is answered)

- **Path curve `legs`:** `{ "curve": "legs", "legs": [[ticks, across a tick, forward a tick], ...] }`. The target
  flies each leg in turn and keeps the last leg's velocity after it. A leg of `[90, 0, 0]` is a hold. This one
  curve writes a dive that levels out, a park-and-leave, a V's break, and a heavy that lingers.
- **Timeline entry `mirror: true`:** the path's across is flipped, so one path serves both sides.
- **Timeline entry `warn: N`:** N ticks before the group's first spawn the simulation writes a `warn` event
  (edge, across); the drawing blinks an arrow at that edge until the spawn. Only used if he takes proposal F10.
- **Pattern bullets `turn`:** radians off the bullet's own line, so a pattern can fire a fixed fan.
- **Score:** the simulation adds a destroyed enemy's `points` (and a boss part's); `stage_end` carries it.
- New bullet flights (`split`, `seek`) are built only if the approved plan uses them.

## 3. The boss format: `data/bosses/bosses.json`

```json
{ "programs": {
    "aim_then_fan": { "cycle": 300, "steps": [
        { "t": 0,   "fire": "aimed", "kind": "aim",      "count": 2, "spread": 0.12, "speed": 1.6 },
        { "t": 120, "fire": "fan",   "kind": "straight", "count": 5, "spread": 0.22, "speed": 1.4 } ] },
    "rings": { "cycle": 220, "steps": [
        { "t": 0, "fire": "ring", "kind": "straight", "count": 8, "speed": 1.2, "turn": 0.2 } ] } },
  "bosses": {
    "test_boss": {
      "name": "TEST BOSS",
      "enter": { "from": [128, 260], "to": [128, 176], "ticks": 150 },
      "hold": { "sway": [48, 480] },
      "dying_ticks": 120,
      "parts": {
        "gun_left":  { "at": [-30, -4], "hit": [8, 8],   "hp": 60,  "points": 500,  "program": "aim_then_fan", "offset": 0 },
        "gun_right": { "at": [30, -4],  "hit": [8, 8],   "hp": 60,  "points": 500,  "program": "aim_then_fan", "offset": 8 },
        "core":      { "at": [0, 6],    "hit": [10, 10], "hp": 160, "points": 3000, "program": "rings", "offset": 0,
                       "waits_on": ["gun_left", "gun_right"] } } } } }
```

- **A boss is a parent with child targets.** The parent has a position and no hit points; each part is a target in
  the one target list, placed at the parent's position plus its `at`, with the one take-damage rule.
- **Arrival.** A stage names its boss: `"boss": "<id>"` and `"ends": "boss_beaten"`. The boss starts on the first
  tick when the timeline has spawned everything and no target is live. It flies from `enter.from` to `enter.to` in
  a straight line over `enter.ticks`; until it has arrived its parts cannot be hurt and do not fire. Then it holds,
  swaying `hold.sway[0]` pixels either side over `hold.sway[1]` ticks (no sway: it sits still).
- **Bosses never escape:** there is no timer and no way out. The boss stays until beaten or the ship fails.
- **Protected parts.** A part with `waits_on` cannot be hurt and does not fire while any part it waits on lives. A
  bullet that reaches it ends there and the drawing shows a dull spark (no damage, so no `hit` sound); the bomb
  does nothing to it. Data checks (design section 7): every part named in `waits_on` exists, and the waiting has
  no loop, so every boss can be beaten.
- **Room.** A stage with a boss keeps as many places in the target pool as the boss has parts: the timeline's
  spawns are refused beyond `cap - parts`. The parts always have room.
- **Parts do not ram.** The ship flies over the boss, as over the browser game's capital ships.
- **Beaten** when every part is destroyed: every enemy bullet is removed, nothing more fires, and `dying_ticks`
  later the stage ends `cleared`. The ship cannot be hit while the boss is dying.
- **With and without.** A flight is started with the boss or without (the stage list's switch; `--boss off`).
  Without it the stage ends by `all_spawned_gone`. The choice is in `stage_start` and in a recording's header.

## 4. Boss fire steps

A program is a cycle length in ticks and steps at fixed ticks of the cycle. Every part runs its program off the
boss's clock (ticks since it arrived), `offset` ticks late, so a row of guns fires in a ripple. **No random
number is drawn anywhere in a boss's fire:** the same fight every time (the owner's rule).

| `fire` | What it does | Fields |
|---|---|---|
| `aimed` | `count` bullets fanned `spread` radians apart about the line from the part to where the ship is at that tick; then straight | `kind`, `count`, `spread`, `speed` |
| `fan` | `count` bullets fanned `spread` radians apart about a fixed direction: straight down the field, turned by `angle` | `kind`, `count`, `spread`, `speed`, `angle` (default 0) |
| `ring` | `count` bullets evenly all round; each ring is turned `turn` radians from the one before (by the cycle's number) | `kind`, `count`, `speed`, `turn` |

`kind` is an enemy bullet kind from `patterns.json` and gives the bullet's hit box and picture; a step's own
direction replaces the kind's flight. Boss parts have no fire budget. A full enemy-bullet pool refuses the rest of
a volley, as everywhere. An unknown `fire` or field is a data fault.

## 5. Play events added (journal version 3)

| Event | Fields, in order |
|---|---|
| `stage_start` | as before, plus the boss id or `-` (last) |
| `warn` | edge (`top`, `bottom`, `left`, `right`), across, forward |
| `boss_start` | boss id |
| `boss_part` | boss id, part id, the gun or `special` that destroyed it |
| `boss_end` | boss id, ticks from arrival to the last part |
| `stage_end` | as before, plus the score (last) |

The design's one `boss` event becomes three names, because an event's fields are fixed by its name. A recording
gets a sixth header line, `boss <id or ->`.

## 6. The HUD's layout (placeholder marks until the art is approved)

The field stays the whole 256 x 224; the two rows are drawn over it.

```text
y 3    SCORE 0012400                [=========|====|-------]     top row: score left; boss bar right
                                                                 (x 136 to 247, 6 high, only while a boss is
                                                                 live; one notch per part; its name is shown
                                                                 under it for 120 ticks at arrival)
       ...                                                       the field
y 200  GUARDIAN: HELIX WAVE                                      the form and its gun, for 90 ticks after a
                                                                 change of form and at the start
y 212  [#][#][ ]         F   [G]   B o                 (*)(*)    bottom row: shields left (one block each,
                                                                 hollow when lost); the three forms in the
                                                                 middle, the flown one framed and bright; the
                                                                 Battloid's plate beside B (solid whole, hollow
                                                                 mending); the special's uses right
```

- **PAUSE panel:** RESUME, RESTART, STAGE LIST; the build line under it. D-pad and fire; Start also resumes.
- **FAILED panel:** MISSION FAILED; time, shot down n of m; RETRY, STAGE LIST.
- **CLEAR panel:** STAGE CLEAR; score, time, hits taken (and the shot-down percent if he takes F12); AGAIN,
  STAGE LIST. Until briefings exist, defeat and clear return to the stage list (design section 12).
- Every text is in the font and fits its box (`test/unit/test_bitmap_text.gd`).

## 7. The stage list (replaces the loadout screen)

One screen, D-pad and fire only: STAGE `< name >` (every stage file with a `name`, proving stages last), BOSS
`< ON / OFF >` (shown when the stage has one), FIGHTER, GUARDIAN, BATTLOID `< gun >`, then START. The build line at
the foot. `--stage <id>` puts the list on that stage; `--guns`, `--boss`, `--bot` and `--capture` skip it as
before. `scripts/view/loadout_screen.gd` and its test are removed.

## 8. Tools added

| Tool | What it does |
|---|---|
| `tools/capture.py <stage> --ticks a,b,c [--replay <file.rec>] [--guns ..] [--boss off]` | Frame capture: runs the game with no owner input (the policy bot, or a stored recording replayed, so the frames are the same every run) and saves a frame at each tick to `tools/out/shots/`. The game's `--capture` takes a list |
| `tools/review/build_signoff.py <stage>` | The sign-off page: the seven items of section 12, each with its evidence (section 10), captured frames, the bot's table on seeds 1 to 20, the budget number, the registry's `--approved-only` result, and the three outcomes |
| `tools/make_shortcuts.py` | Writes `Play <stage name>.cmd` at the root for every stage with a `shortcut` name: it starts the build's stage list on that stage. A test holds them in step with the data |
| `tools/journal/read.py [files]` | The journal reader: the newest run (or the named files) as numbers: time played, flights, hits and what caused them, time in each form, form changes, special uses, failures and their causes, flags |
| `tools/review/build_report.py` | The playtest report page from the reader's numbers; `.claude/skills/playtest-report/SKILL.md` says when and how |
| `tools/budget.py` | Starts the exported game with `--budget`: 100 player bullets, 200 enemy bullets and 40 targets kept live, five runs of 600 ticks, the median tick time written to a file; prints `BUDGET: PASS|FAIL <ms>`. Run for a sign-off |

Each has a tool test (`test/tools/`), and `README.md` lists it in the same commit.

## 9. Art and sound (each on an approval page before it goes in)

| What | Route | Page |
|---|---|---|
| The CHIMERA: three forms, banking frames, the form-change in-between frames | Blender (`tools/art/blender_chimera_test.py` is the pattern) | Art page 1 |
| The stage's enemies and the boss (hull, guns, core, wreck) | Blender | Art page 2, after the plan is approved (it fixes which enemies) |
| Effects: shots of the six guns, enemy bullets by kind, sparks, explosions, the bomb | Blender | Art page 3 |
| HUD marks (shield, form letters, plate, bomb) | Drawn to the rules; small enough to draw by script | With art page 3 |
| Sounds owed (O9): vulcan, helix wave, shotgun, armor plate breaking; and any new sound the stage needs (boss part destroyed, boss beaten, warning) | The sound tool, old chain, like the seventeen he chose | A sound page, several takes each |
| The stage's song | Progressive B, approved for planet 1's top-down stages | None needed |
| The backdrop | Drawn by the game (design section 13): the starfield, to his approval on a frame | With art page 3 |

Blender and the sound tool cost nothing. No Retro Diffusion take is planned; if one is ever offered, its cost and
the balance are on the page first.

## 10. The sign-off list of section 12, and how each item is shown

| # | Item | Shown by |
|---|---|---|
| 1 | All three forms fly and fire, both guns of each selectable from the stage list | A frame of the stage list; a frame of each form firing each gun (six, from stored recordings); the replay test's check that the stage's recordings hold all three forms and a kill by each of the six guns |
| 2 | An enemy for each enemy-bullet kind it uses | A table from the stage's data: each kind, the enemy or boss part that fires it; a data test that no kind the stage loads goes unfired |
| 3 | Started with its simple boss and without | Two stored recordings (boss on, boss off) with their `stage_end` lines; frames of both; the stage list's switch |
| 4 | HUD, pause, defeat and clear all work | Frames of each panel; an integration test that walks pause, resume, failure to the list, and clear to the list |
| 5 | Every play event the stage can cause is written | A test: across the stage's stored recordings and a forced failure, every event name in `SimEvents.FIELDS` the stage can cause appears; the journal test that each is written with named fields |
| 6 | Replay, bot and budget tests pass | The full suite's result line; the bot's table on seeds 1 to 20; `tools/budget.py`'s line from the exported build |
| 7 | Everything it loads is `approved` | `python tools/art/registry.py --stage <id> --approved-only`, its output on the page |

## 11. Tests

- `test/unit/sim/`: `test_sim_boss.gd` (arrival, sway, each fire step's bullets exactly, the ripple offset, a
  protected part takes nothing and does not fire, the kept room, beaten and the dying ticks, with and without,
  no random draw during a boss's fire, every data fault); `legs`, `mirror`, `warn`, `turn`, score.
- `test/unit/`: the stage list's choices; the HUD's layout values and panels' choices; every text fits.
- `test/replays/`: the stage on seeds 1 to 3 with first guns, with second guns, and boss off.
- `test/bots/`: the bot on the stage, seeds 1 to 20, the design's two extremes.
- `test/integration/`: the panels' walk; the stage with the drawing attached gives the same events.
- `test/tools/`: one file per tool of section 8.

## 12. What this plan changes in the design's starting notes

- The `boss` event is three events (section 5).
- "With its simple boss and without" is a switch on the flight, not a second stage file.
- The stage's enemies fly `legs` paths; the browser game's random traffic clock is not carried over.
- 1943's turret firing could not be sourced (see the research section), so the boss's programs come from the
  browser game's and the catalog's "readable turret programs".

Nothing in the design's technical plan is changed.

## 13. Order of work

1. This plan. 2. The stage's plan page, to the owner. **While he reads:** 3. the boss format and fire steps on
`test_boss` in a proving stage, `fixture_boss`; 4. the HUD's layout and panels with placeholder marks; 5. the stage
list; 6. the tools of section 8; 7. the sound page (O9) and art page 1 (the ship). **After his answer:** 8. the
stage's formats of section 2, the stage and its boss; 9. art pages 2 and 3; 10. recordings, the bot test, the
budget run; 11. the build, the "what to try" list, the sign-off page; 12. his outcome recorded.

## 14. After the owner's first answers (2026-12-04)

- The stage's plan was sent back to be revised from the 1943 research; the revised page is the plan of record
  (`tools/review/pages/phase-f-stage-plan.json`, card R lists the changes). If he takes N2, section 2 gains one
  more format item: a timeline entry's `launch` (`{spawn, count, every, limit}`), planes started from a living
  plane's position, refused like any spawn when the pool is full. If he takes N1, the pass far below is drawing
  only. The long hull is drawing only as well: the boss format of section 3 does not change (`enter` already
  brings it in from the top).
- The ship's art is approved and installed with four in-between frames a change (tech-design F17, F18).
- The helix wave, shotgun and plate sounds are chosen and installed. The vulcan's is on its second round.

## 15. The boss is flown over (the owner, 2026-12-04)

The table in section 1 left the hull flown in passes for Phase I. The owner asked for it here ("the player
continues to fly over the boss and fight all the guns ... the ship appears to turn around and go back the
opposite way ... until the boss is destroyed"). This changes the phase's "simple boss" on his word.

- **Format.** A boss has `enter` (it holds; `test_boss` keeps this) or `pass`: `{"across": 128, "length": 480,
  "speed": 0.85, "turn_ticks": 180}`. A part's `at` is across from the centre line and forward from the hull's
  middle, as the hull lies on the first pass (bow down the field).
- **A pass.** The hull starts with its near end at the top of the field and runs down it at `speed`. A part can
  be hurt and fires only while it is on the field. An `aimed` step is not fired by a gun the ship has passed
  (less than 24 up the field from it); fans and rings fire wherever the ship is.
- **Coming about** (changed the same day at his word: the pass back runs backward). When the far end has gone
  by with parts alive: enemy fire is cleared, nothing can be hurt for `turn_ticks`, the boss's clock stops and
  the ship comes about (tech-design F36); then event `boss_pass` and the hull runs back up the field from under
  the ship. It is never turned. There is no limit on passes: it never
  escapes. Beaten, it runs on down the field while it breaks up.
- **Drawn** from the hull's picture and the parts' pictures (asset map `boss.<id>`); a destroyed part stays as a
  burning wreck; a part that cannot be hurt yet is darker. While the ship comes about its form's own
  frames play and the stars slow, stop and run the other way. The HUD names the coming pass.
- **METHYL PICKET** on hull B2: guns at the bow pair, fore pair, aft pair and stern; the bridge amidships, shut
  until the seven guns are gone.

**2026-12-05, after his answers and his notes on build CA4DC90:** the ship stays where it is when it comes about;
no armor plate (the HUD has no plate mark); the laser charges by itself; volumes rescaled. Tech-design F40 to F44
and `docs/decisions.md` hold the detail and replace what sections 5, 9 and 15 above say on those points.
