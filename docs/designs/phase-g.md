# Phase G plan: the side-view mode

Written 2026-12-05, before building, after reading `Playtest Notes.md` whole, the 2026-12-05 entries of
`docs/decisions.md`, the design's Phase G section and its sections 4 and 12, `docs/rules.md`,
`docs/research/shooters.md` with its new U.N. Squadron section, `legacy/js/side.js` and `legacy/js/bosses.js`
(with what they call in `game.js` and `weapons.js`), and the simulation as Phase F left it.

- **Goal** (the owner's re-plan, 2026-12-05). Earth's planet mission: a U.N. Squadron-style side-view stage of 4
  to 5 minutes that ends in the HISTONE BUNKER, a ground fortress; signed off.
- **Exit check.** The owner has approved the stage's plan page; the sign-off list of the design's section 12 is
  met; the mission measures 4 to 5 minutes with its boss; his outcome is recorded.

**The owner's calls in this phase:** the stage's plan (waves, the fortress, borrowed ideas, each form's job in
side view, how the fortress is re-flown, the mission's name); every picture, backdrop, effect and sound; every
cent; the sign-off. **Nothing of the stage is built before his answer to the plan page.** No new guns.

## 1. What the browser game does, and what is kept

| It does | Kept | Why |
|---|---|---|
| Ground line; the ship flies free above it and cannot reach it; the fortress is scenery that shots and the ship pass over | Yes | The design's play space; the owner's open-sky rule |
| Two ground kinds, SAM and tank, riding the scroll and firing aimed shots | Yes, plus a fixed gun | The plan page offers them |
| Air patterns: sine lines, swoopers, bombers, gunships, parked snipers, planes from behind with an edge arrow | The patterns as `legs` paths; planes from behind only if he says so | Its own comment: "no ambushes from behind in the first mission" |
| A random event clock | No | Stages are fixed timelines (Phase F) |
| The CHIMERA's Guardian fires a level forward fan in side view | No | The design gives the Guardian the ground: forward and down. His to confirm on the page |
| Fortress 1272 long (three of its screens), parts by bay: 6 turrets, 2 launchers, 1 elevator, 1 radar, 1 core | The make-up, at 768 long (three of our screens) | Offered on the page |
| Core shielded while a turret stands | No | He ruled for METHYL PICKET that the bridge can be hit from the start |
| Passes with the whole field mirrored | The passes; how they are flown is his choice on the page | Top-down's come-about is his own design |
| The silencing beam, the loose gun, a second form | No | Silencing is Phase L; the first fortress is kept plain |
| Fixed programs rippling along the guns; only what is on screen fires | Yes | His standing rule |

## 2. The side-view rule set (`scripts/sim/modes/side_view.gd`)

- Play space as the design's section 4: a pair is (forward, up). Forward 0 to 256 is screen x; up 0 to 224 runs up
  the screen; **the ground is at up 24**, which is above the HUD's bottom row. Enemies come from forward.
- The simulation keeps its two numbers, `x` and `y`: in side view `x` is forward and `y` is up. Play events keep
  their field names; `docs/process.md` says what they mean in each mode.
- The ship starts at (48, 124), moves on both axes, and its center stays 8 from the field's edges and 10 above
  the ground. No form is slowed on a diagonal (as top-down).
- A bullet of either side that reaches the ground ends there (a blast goes off there). A target is removed 16 past
  the field, a bullet 8.
- **The simulation asks its mode, not `SimTopDown`.** A mode is an object with `start()`, `move()`, `off_field()`,
  `grounded()`, `forward_axis` (the axis guns fire along and a flown boss runs along) and `pass_span` (the field's
  length on that axis). `Simulation` and `SimBoss` take it from the stage's `mode`. Top-down's numbers do not
  change: every stored recording must replay unchanged, and that is the test.

## 3. Formats added

- **`data/ship/form_roles.json`, `guns.json`:** a `side_view` block beside each `top_down` block. A gun's
  `from` and `velocity` are (forward, up). `facing` turns them about the forward axis.
- **`data/enemies/enemies.json`:** the side-view kinds, among them the first with `"layer": "ground"`. A ground
  enemy must fly a path with `"curve": "ground"`: it stands on the ground line (its center half its height above
  it) and moves back with the stage's scroll, plus its own `drive` in pixels a tick.
- **`data/stages/<id>.json`:** `"scroll"`: pixels a tick the ground moves back (the backdrop and every ground
  path read it; a flown boss slows it to its own speed). A ground enemy in a stage without `scroll` is a fault.
- **`data/enemies/patterns.json`:** bullet kinds the plan page's answers add (a rising shot; a seeking missile if
  he takes it), each with its `flight`.
- **`data/bosses/bosses.json`:** unchanged in shape. A `pass` boss in a side-view stage runs along forward;
  `across` is then its height above the ground line (0 for a fortress), and parts are (forward, up) from its
  middle at ground level. A part may carry `"launch"` (the planes a target launches, as Phase F's heavy) and
  `"optional": true` (it need not be destroyed to beat the boss): both new fields.
- **`data/art/asset_map.json`:** a `side_view` picture set for the ship and each enemy; the fortress's picture,
  its wreck picture and its parts' looks; the backdrop's layers.

## 4. Drawing (`scripts/view/stage_view.gd`)

- The projection for side view: screen x = forward, screen y = 224 - up.
- The backdrop is drawn by the game (design section 13): bands of sky, far hills and a ground strip that follow
  the stage's scroll and never set it. Its look is the owner's, on a page.
- The ship's side pictures: level, nose up and nose down for each form; the changes of form; the coming about.
- A fortress: its picture on the ground, a destroyed part's bay replaced from the wreck picture.

## 5. The bot, tests and tools

- `PolicyBot` reads the mode for which axis is "ahead"; in side view it holds a height, steps out of a bullet's
  line and takes the Guardian over ground targets.
- Unit: the rule set (bounds, ground, off-field), ground paths, guns per form in side view, a flown boss along
  forward, `launch` and `optional` parts, data faults. Replay: every top-down recording unchanged; new recordings
  of the side-view stage on seeds that clear it and one that fails. Bot: the stage on seeds 1 to 20. Budget: the
  stage in the exported build.
- `tools/capture.py`, `flight_gif.py`, `build_signoff.py`, the journal reader and the report need no change in
  shape; each gets a side-view case in its tests.
- The tests stay near 25 seconds: the long stage's bot runs go where ORBIT PATROL's are (the full suite only).

## 6. Art and sound (each on a page before it goes in; nothing bought before his yes to a stated total)

| What | Route | Cost |
|---|---|---|
| The CHIMERA from the side: three forms, pitch frames, changes of form, coming about | Blender, the approved models rendered from the side | None |
| The air enemies from the side (the approved models) and the new ground machines | Blender | None |
| Their shots, and any new effect (a ground blast) | Blender | None |
| The HISTONE BUNKER's walls | Retro Diffusion: RD Lite prototypes first, then RD Pro on his pick in pieces of at most 256 a side; clear ramparts with no guns painted on | Stated on its page; balance $8.10 |
| The bunker's guns, launchers, lift, mast and core, and each one's wreck | Blender | None |
| The backdrop | Drawn by the game | None |
| Sound: Trance E (approved for planet 1's side-view stages); the approved effects; any new one on a sound page | The sound tool | None |

## 7. What this plan changes in the design's starting notes

- "A simple ground boss" is the HISTONE BUNKER itself (the owner, 2026-12-05).
- The stage is one of Earth's two missions, not a proving stage, and runs 4 to 5 minutes.
- The browser game's Guardian did not fire down in side view; the design's does. Put to him on the page.

Nothing in the design's technical plan is changed. Engineering decisions made while building go in
`docs/tech-design.md` section 16 as G1 onward.

## 8. Order of work

1. This plan. 2. The stage's plan page, to the owner. **While he reads** (none of it depends on his answers):
3. the mode object and the side-view rule set, with every top-down recording unchanged; 4. the `side_view` gun and
role blocks' format and the ground path, on a proving stage `fixture_side` drawn as blocks (never on a build's
stage list); 5. the projection and a plain backdrop. **After his answer:** 6. the stage and the fortress as he
approved them; 7. the art pages (the ship from the side; the enemies and ground machines; the bunker, with its
cost first); 8. the sound page if anything new is needed; 9. recordings, the bot test, the budget run; 10. the
build, the "what to try" list, the sign-off page; 11. his outcome recorded. Stop. Phase H is not started.
