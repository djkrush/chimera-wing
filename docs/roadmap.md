# Roadmap

What is done, what is waiting on the owner, and what is next. A new session reads "Now" and "Open" first.

## Now

- **The phases are re-planned for two missions a planet: he approved the plan 2026-12-05** (the page "Chimera
  Wing: the phases re-planned for two missions a planet", https://claude.ai/artifact/HiF5dDh5DH6VHPLvDhQHM3; his
  answers in `docs/decisions.md`). The order is **G, I, J, K, H, L**; a phase keeps its letter. Earth is ORBIT
  PATROL ending in METHYL PICKET (space, top-down) and a side-view mission ending in the HISTONE BUNKER (planet),
  and **Phase G builds the HISTONE BUNKER itself**. ORBIT PATROL stays near 3 minutes (his exception to 4 to 5).
  METHYL PICKET's fight is made longer in Phase I with its guns left at 8; numbers go to him on a page first.
- **Phase G, the side-view mode, is in progress** (plan `docs/designs/phase-g.md`). **He approved the stage's
  plan 2026-12-05** (`docs/decisions.md`): the mission is SURFACE STRIKE, ending in the HISTONE BUNKER; the
  Guardian fires forward and down; the bunker is flown by coming about; missiles seek and can be shot down; no
  planes from behind; the radar bonus and PASSES; no boss song.
- **Side view is built and playable on placeholder art** (2026-12-05; tech-design G1 to G11): SURFACE STRIKE
  (`data/stages/surface_strike.json`), the bunker alone (`boss_histone_bunker`), the block-drawn proving stage
  `fixture_side`, recordings, the bot's side-view play. The bot clears the mission on 2 seeds of 20, in 4:05.
  **Changed from the plan page, told to him:** the core takes 360 (the page said 120) and three waves were added,
  so the mission reaches 4 minutes (G11).
- **His answers on the first art page (2026-12-05; `docs/decisions.md`):** the seven planes from the side are
  approved and installed; the Battloid, the ground machines and the bunker's parts were sent back (round 1); he
  wants backdrop takes; four RD Lite wall prototypes were bought at his yes ($0.20, balance $7.90, in the vault
  `tools/art/bought/bunker_walls/`, task 6eeae7d2-9077-4f1f-b9e1-97e7b19314a7, **never send it again**).
- **Approved and installed 2026-12-05 (second art page; `docs/decisions.md`):** the CHIMERA from the side as a
  whole package, the ground machines with the missile and flak shell, the bunker's parts. Everything SURFACE
  STRIKE loads is approved; what it lacks is the bunker's walls, a backdrop and a ground picture (the game draws
  plain stand-ins).
- **Bought 2026-12-05 at his yes** ($1.00, balance $6.90; task ids in `docs/decisions.md`, **never send again**):
  four takes each of a future base (`tools/art/bought/bunker_walls/bunker_base_lite_*`), three backdrop subjects
  (`tools/art/bought/backdrops/`) and a ground strip (`tools/art/bought/ground/`). The game draws picture layers
  (G15); take 0 of each backdrop and ground strip 0 are in the build as stand-ins.
- **Answered 2026-12-05 (`docs/decisions.md`):** Base 1, used as bought (two screens long, free), Mountains 1,
  Ground 0. Installed as approved (`assets/boss/bunker_base.png`, `assets/backdrops/`), colors rounded to 15-bit
  only; the stand-ins and the other two backdrop files removed; the bunker's parts stand on the base's pedestals,
  port and bay; its pass is 512 long. No wave was added: the bot now needs five passes, and the mission measures
  about 4:21 (G17). Recordings re-made.
- **Answered 2026-12-05:** "All failed. Move on and we will revisit blender effects on side-view and the rest of
  the game when we have something to play first." The clouds, dust and smoke are out of the game (the tool
  `tools/art/blender_weather.py` and the `drift` layer stay for the revisit, O16). Claude reads "all" as the three
  effects; the fit of the parts on the base (card F) has no clear answer and is asked again on the sign-off page.
- **Sign-off of SURFACE STRIKE, 2026-12-05: REVISE (round 1).** His words: "The entire side view is bad. The
  graphics are not good. The animations are poor. Besides the backgrounds and boss fortress graphic it needs a
  total redo". Kept: backdrop, ground, the bunker's base. To redo: every side-view sprite and animation (ship,
  planes, ground machines, shots, the bunker's parts). **Phase G is not done.** Next: his answers on how the redo
  is made (route, money, what is worst); nothing is built or bought before them.
- **The redo: Retro Diffusion pictures he picks, made into Blender models** (his word, 2026-12-05: "Use the
  current selections and make them in blender with the same detail"; `tools/art/blender_pixel.py`, G18). The ship is **one model that transforms** (his word after the first version switched between three models: `tools/art/blender_rig.py`, G19); the page is at its second version. Bought
  so far $1.20, balance $5.70 (task ids in `docs/decisions.md`, **never send again**; vault
  `tools/art/bought/side/`). Picked: Fighter 3, Guardian 3, Battloid 0, drone 2, tank 2, tower 2. The ship, the
  drone and the tank are in the game as placeholders. **With him now: the page "your picked sprites made in
  Blender"** (https://claude.ai/artifact/Y5iboe1Uq6Xd6eqUnc9iic; `tools/review/pages/phase-g-redo-blender.json`). **After his
  answers:** what he approves moves out of `assets/placeholder/` and is marked approved, and the old Blender side
  files (`assets/ships/chimera_*side*`, `assets/enemies/*_side.png` as replaced) are deleted with their registry
  lines; the tower is fitted to the pedestals by a drawing offset, not by moving its hit box; the 13 pictures
  still missing (six planes, flak gun, missile site, missile, battery, lift, mast, core) are bought only as he
  says on card N, each with its group's pick as `reference_files`; wrecks of the bunker's parts are still to solve.
- **Phase A is done** (2026-12-03): the browser game is closed out at `js-final` and moved to `legacy/`; the Godot
  project, the test command, the build, the approval-page builder and the documents exist.
- **Phase B, sound, is done** (2026-12-03; plan `docs/designs/phase-b.md`; every step and every verdict in
  `CHANGELOG.md` and `docs/decisions.md`). Installed and approved: Progressive B (top-down stages) and Trance E
  (side-view stages) for planet 1, Ambient G for the carrier's menus, the main menu song (the browser game's title,
  ported), the browser game's three jingles, seventeen effects. The vault holds 26 candidate songs. New songs are
  ambient, progressive, trance or techno, on approved instruments only; he does every mix on a mixing page.
- **Phase C, the art test, is done** (2026-12-04; plan `docs/designs/phase-c.md`). **The art route is Blender**
  and **the font is the browser game's** (`assets/font/font.png`, approved): his picks on the page "Chimera Wing:
  the art route and the font" (https://claude.ai/artifact/DuACSctLzsMbq5qzmwZe9x), in `docs/decisions.md`. Built: the converter
  (`tools/art/snes_convert.py`), the import of the browser game's art (`tools/legacy_export/import.py`), 46
  sprites in `assets/placeholder/` (all placeholders, to be replaced by Blender art or approved one by one), the
  Blender take (`tools/art/blender_chimera_test.py`, the pattern for Phase F's models), the Retro Diffusion
  tool (`tools/art/rd.py`) and the takes page builder (`tools/review/build_art_takes.py`).
- **Retro Diffusion:** four RD Lite pictures were made on 2026-12-04 at his word ($0.20; balance after $10.78)
  and are on the page as takes 3a to 3d. He picked Blender before seeing them; **the route stays Blender unless
  he picks again on the page**. The key is in `~/.config/retrodiffusion/api_key` (how to use it: `CLAUDE.md`).
- **Phase D, the simulation core, is built** (2026-12-04; plan `docs/designs/phase-d.md`): the simulation with no
  nodes in it, one input byte a tick, the seeded random source, recordings, the journal, the two bots, the
  registry's `--stage` check, and the fixture stage `fixture_min` (the Fighter, the twin cannon, one enemy). The
  exit check is walked in `CHANGELOG.md`. **The first-look build is with the owner** (`Play Chimera Wing.cmd`); it
  is not a sign-off.
- **For his first look, his to judge:** the ship's speed on the narrower screen (the design's number is the
  browser game's, unscaled: `docs/tech-design.md` D4), and anything else about how it feels. His notes go in
  `Playtest Notes.md`.
- **Phase E, the ship, is done: he approved it on build 40C13CD** (2026-12-04; plan `docs/designs/phase-e.md`; his picks and words in
  `docs/decisions.md`). Three forms; six guns (twin cannon and vulcan, 3-way spread and helix wave, piercing
  laser and shotgun); the bomb, two uses; the Battloid's armor plate; a loadout screen in place of the hangar.
  The exit check is walked in `CHANGELOG.md`.
- **His three notes on build 0B56BB6, answered:** no ground targets in top-down (removed, and now a data fault);
  a spark and the `hit` sound when an enemy is hurt; a change of form drawn over 12 ticks (a stand-in until
  Phase F's art has the in-between frames).
- **His notes on build 1B680DD, answered:** the gun pod is replaced by the vulcan; the spread fires every 10
  ticks (was 15); the shotgun's pellets do 3 and reach 130 pixels.
- **For his play to judge:** the vulcan, the stronger spread and shotgun; the helix wave as built is Claude's
  reading of his words; the ship's speed (still open from Phase D).
- **Owed to him, small:** a sound page for the three second guns (each borrows its form's first gun's sound) and
  for the armor plate breaking (it plays the hit sound). Nothing else in Phase E waits on him.
- **Phase F is done: he approved the top-down mode on 2026-12-05** ("OUTCOME: Approved" on the page "Chimera Wing:
  sign-off of ORBIT PATROL", https://claude.ai/artifact/W2B8mHFwvZtKKn3jGPyrkM, build 4D8B900; provisional until
  played inside a real Earth mission). What follows in this section about Phase F is its history.
- **Next is Phase G, the side-view mode, in a new session.** It starts with its phase plan. Before that plan:
  re-plan the phases after G for two missions a planet, each ending in a boss, with bosses for the ring and
  behind-the-ship modes too (`docs/GDD.md`), and bring it to him. Still open from F: whether ORBIT PATROL is
  lengthened to 4 to 5 minutes (O13); whether the boss is too easy since its guns went to 8.
- **Phase F, the top-down mode, is in progress** (2026-12-04; plan `docs/designs/phase-f.md`). **The stage is
  built:** ORBIT PATROL (`data/stages/orbit_patrol.json`) with its boss METHYL PICKET, to the plan he approved
  2026-12-04 (`docs/decisions.md`), with recordings, a bot test and its shortcut `Top-Down Stage.cmd`.
- **Not yet signed off.** 2026-12-04 he picked hull B2 as the look, asked for another like it by RD Pro, sent the
  guns and bridge back a third time, and changed the boss: **it is flown over in passes until destroyed**
  (built: phase plan section 15, tech-design F33 to F35). Hull B2 and the third guns and bridge are in the
  build as placeholders then (since 2026-12-05 the approved slab is `assets/boss/hull.png`, `tools/art/boss_install.py`). The eight bought hulls are
  kept in `tools/art/bought/boss_hull/`, **never to be bought again**.
- **Done since (2026-12-04, his answers and his notes on build E584607; `docs/decisions.md`):** the pass back runs
  backward and the ship comes about with a flip for each form; guns and bridge approved and installed; four RD
  Core hulls bought ($0.40, balance $9.98, **never again**: they were drawn from his B3 by Claude's mistake);
  the real B2 is in the build; waves filled; charge laser; MUSIC and SOUND on the PAUSE panel; `Top-Down Boss.cmd`.
- **Done 2026-12-05 (his answers to both pages and his notes on build CA4DC90; `docs/decisions.md`):** the ship
  stays where it is when it comes about; the Fighter's flip, the beam and the two laser sounds approved and
  installed; the Guardian's and Battloid's flips redone as a backflip with a half twist; the gun pod taken off
  the Guardian; the Battloid's armor plate removed; the laser charges by itself and fires every half second with
  fire held; volumes rescaled; four RD Core takes bought from the real B2 ($0.40, balance $9.58, task id
  ece30460-db04-4f36-a003-915efb10b75a, **never again**; they came back almost the same as B2); the tests run in
  about 20 seconds.
- **With him now:** "the B2 hulls, the backflips and the Guardian" (https://claude.ai/artifact/L5JsdZUWc7GU15y5nGbvdU,
  the earlier page's next version). **After his answers:** install the hull he picks to `assets/boss/` as
  approved and the two flips; re-make recordings; then the sign-off page.
- **His change to the whole game, 2026-12-05:** every mission ends in a boss, a planet is two missions (space,
  then the planet), 4 to 5 minutes each, and the briefing tells the enemies and the boss (`docs/GDD.md`,
  `docs/rules.md`). **The phase table below is not yet re-planned for it** (O12, O13): phases H, I and K were
  built on four missions.
- **Superseded:** the page "the boss flown over" (https://claude.ai/artifact/Nh4v717XLSBS63e8ZeND5Y: the fight moving, the third guns and bridge, and the price
  of an RD Pro hull: nothing is bought until his yes). **After his answers:** buy and show the RD Pro take if
  he says yes; install what he approves to `assets/boss/` as approved; move the parts to that hull's deck;
  re-make the recordings; then the sign-off page (`python tools/review/build_signoff.py orbit_patrol`).
- **Answered 2026-12-05:** flips approved and installed, the Guardian without its pod confirmed, staying put
  good. The hull: the bought ones read as water battleships; he wants space-hull prototypes after two pictures of
  his, then RD Pro on one. Two RD Lite requests are written (`tools/art/requests/boss_hull_space_*.json`, $0.40
  together, balance $9.58) and **wait for his yes to the cost**.
- **2026-12-05, later:** the eight prototypes are bought ($0.40, balance $9.18) and on the page "space hull
  prototypes"; ring and behind-the-ship missions get bosses; **ORBIT PATROL has no boss for now** (the boss is on
  its own stage, `Top-Down Boss.cmd`).
- **For later (his words, 2026-12-05):** a water battleship as the boss of an atmosphere mission; the sixteen
  bought hulls are kept for it.
- **For later (his words, 2026-12-04):** boss ships with elevators that launch fighters, and missile batteries.
- **Decided 2026-12-04 and in the game:** the CHIMERA; the explosions; all shots, the bomb, the seven enemies
  with banking, the shield item; the sounds of the four second guns, the plate, the item and the boss beaten;
  BOOM for big things.
- **Built while he reads** (none of it depends on his answers): the boss format and fire steps on a test boss
  (`fixture_boss`), the HUD's layout and panels with placeholder marks, the stage list with the gun and boss
  switches, frame capture, the stage shortcuts tool, the journal reader, the playtest report page and its skill,
  the budget test (under 1 ms from source after one loop was tightened), the sign-off page builder.
- **Still to do in Phase F after his answer:** the stage's formats (`legs` paths, `mirror`, `warn`, pattern fans),
  the stage and its boss; the art pages (the ship with its form-change frames, the enemies and the boss, the
  effects, all by Blender); the sound page (O9, and any sound the stage adds); recordings, the bot test, the
  budget run on the build; the sign-off page and his outcome.
- **To check before writing new music styles:** `compose.echo_at(bpm)` halves a three-sixteenth echo to one and a
  half sixteenths below 188 BPM, so echoes fall between the sixteenths in every style. He approved 26 songs with
  it, so it is not changed; raise it with him first.
- **For Phase D's music player:** play a song from the start of its file and let Godot loop it (the import
  file holds the loop offset); never start a loop from the middle without a short fade.
- **Upkeep still listed (Claude's, not the owner's):**
  1. Clean-up (decision B27): remove the breakbeat and drum and bass style code and their tests (retired
     2026-12-03; down-tempo stays while take G's is a candidate), the second instrument group, `drive`, and the
     turned-down clean instruments with their tests. The song pages before the mixer (`phase-b-songs*.json`)
     no longer build and are records only.
  2. The Python suite takes about 200 seconds, most of it rendering: cache renders by a hash of the song file.

## Open

Waiting on the owner (**first: the side-view stage's plan page**, link under "Now"; O10, the top-down plan, was answered in Phase F; O1 and O2, the instruments and the first songs and effects, were answered in Phase B; O4,
the second guns and the special, in Phase E):

| # | What | Where he answers | Needed by |
|---|---|---|---|
| O3 | Nothing he must do. The four Retro Diffusion pictures are on the Phase C page; if they change his mind about Blender he says so | The page "Chimera Wing: the art route and the font" | Before Phase F's art |
| O5 | Whether the ring and behind-the-ship modes are first judged on stand-in art | Chat | Start of Phase H (after the milestone) |
| O15 | Whether a repeatable mission also ends in a boss | Chat | Phase L |
| O16 | Blender effects for side view and the rest of the game (clouds, dust, smoke failed 2026-12-05): revisit "when we have something to play first" | A page, when he says | After the playable milestone |
| O6 | How short takeoff and landing are, and whether they can be skipped | Chat or a page | Phase J |
| O7 | Silencing, redesigned | A page | Phase L |
| O8 | The economy's unit (a rule per system is proposed) | Chat | Phase L |

Claude's, not yet done:

| # | What | When |
|---|---|---|
| C1 | Done 2026-12-04: 1943 is in `docs/research/shooters.md`. How its turrets fire and how its HUD is laid out could not be found in writing | - |
| C2 | Research Gyruss and Afterburner, and a behind-the-ship game that has boss fights (After Burner is believed to have none: check) | Before Phase H's plans |
| C3 | Decide which approach mode comes first, ring or behind-the-ship | Start of Phase H |
| C4 | A memory check on the Godot build (playtest note 24) | Phase K, and at each later sign-off |

## Phases

| Phase | What | Status |
|---|---|---|
| A | Foundations: close out the browser game, project, documents, approval pages | **Done 2026-12-03** |
| B | Sound: the offline sound tool, sound effects, the Acen song skill, first songs chosen | **Done 2026-12-03** |
| C | Art test: the CHIMERA Fighter three ways, to choose the art route; the font | **Done 2026-12-04**: Blender; the browser game's font |
| D | Simulation core, with a ship flying on screen (a first look for the owner, not a sign-off) | **Built 2026-12-04; the first-look build is with the owner** |
| E | The ship: three forms, a second gun per form chosen, one special | **Done 2026-12-04: approved on build 40C13CD** |
| F | Top-down mode, signed off | **Done 2026-12-05: approved on build 4D8B900** |
| G | Side-view mode: Earth's planet mission, 4 to 5 minutes, ending in the HISTONE BUNKER, signed off | In progress |
| I | METHYL PICKET's fight made longer, its guns left at 8 (ORBIT PATROL itself stays near 3 minutes) | |
| J | The carrier: briefings that show the mission's enemies and its boss with the Voss and Mira story, hangar, takeoff and landing with save, title screen and pilot choice | |
| K | Earth's two missions assembled: **the Planet 1 milestone, played by the owner** | |
| H | Ring mode and behind-the-ship mode, each a mission of 4 to 5 minutes ending in a boss, one at a time | |
| L | A pause in planet building: rebalance, silencing and TET capsules, more specials, shop, star map, repeatable missions | |

**The order is the table's: G, I, J, K, H, L** (the owner, 2026-12-05). A phase keeps its letter so older notes
stay right. Bosses are no longer a phase: each is built with its mission. Exit checks since the re-plan:

- **G:** the stage's plan page approved; the sign-off list of the design's section 12 met; the mission measures 4
  to 5 minutes with its boss; his outcome recorded.
- **I:** a page with the boss's new numbers approved; recordings re-made; his outcome on a short sign-off page.
- **J:** the text of Earth's two briefings approved (every science fact checked, with its source) and each screen's
  art and sound; one flight goes title, pilot, briefing, hangar, takeoff, mission, boss, landing, save; a failure
  returns to that mission's briefing; a saved game loads.
- **K:** he plays title to Earth freed on one build; the top-down and side-view approvals stop being provisional or
  one is sent back; a memory reading; a playtest report; his verdict recorded.
- **H:** for each mode a short design document, its plan page approved, the sign-off list, his outcome (approved,
  revise or left out).
- **L:** planned when reached.

Phases A to F: goal and exit check are in the design. Sign-off outcomes are recorded here as they happen.

## Ideas

Every idea in `legacy/FUTURE.md` (F) and in the playtest notes of September and October 2026 (P), with where it
stands. **Status: confirmed by the owner on 2026-12-03, every row as written** (`docs/decisions.md`). Rows marked
"Decided" were his before that day; rows marked "Proposal" were Claude's and are now his too. A proposal that
says "offered on a plan page" is still his to take or leave on that page. P numbers are the notes' own.

Three places: **a phase** (A to G and I to K, the road to the Planet 1 milestone; H follows it), **Phase L** (the pause right after
it), **after the milestone, unscheduled** (a candidate, with no date), or **dropped**.

### In a phase before the milestone

| ID | Idea | Place | Note |
|---|---|---|---|
| P1 | Hangar: choose the loadout for a mission | Phase J | Decided. Two guns per form. "Each ship may excel at different mission types" waits for more hulls (F15) |
| P3 | Side-view boss should not look like a beached battleship | Phase G | Decided. Ground fortresses |
| P4a | More mission types: "Galaxian circle play" | Phase H | Decided. The ring mode, Gyruss style |
| P4b | More mission types: trench run | Phase H | Proposal: a trench is a stage theme for the behind-the-ship mode, raised on that mode's plan page |
| P13 | Space battle, then sky battle, then land battle | Phases F, G and K | Decided 2026-12-05: two missions a planet, space then planet, each ending in a boss. The "exit ship" part is dropped |
| P19 | Hide shots and effects when the ship lands | Phase J | Decided |
| P21a | Boss art as good as the carrier's | Phases F and G | The quality bar for Earth's two bosses, judged on their art pages |
| P23 | Too easy; weapons maxed after the first stage | Phases E to G | Decided. No weapon levels earned in flight; difficulty set by playtesting from the first mode |
| P24 | Check memory use | Phase K | Proposal: one memory reading on the milestone build, repeated at each later sign-off |
| P25 | Remove the Galaga-style stages; planet on top | Phase H | Decided: Galaga stages removed, the ring mode replaces them. Proposal: "planet on top" is a backdrop question for the ring mode's plan page |
| P26 | Enemies that stay on screen, take more hits and keep shooting | Phase F | Decided |
| F1 | Guns as parts fitted in a hangar (M1) | Phases E and J | Two per form, all owned from the start |
| F7 | Traffic: enemy groups on a timeline in weight classes (M3) | Phase F | The wave model the top-down plan starts from |
| F8 | Gunship mini-boss; the heavy that lingers (M3) | Phase F | With P26 |
| F9 | Red squadron bonus (M3) | Phase F | Proposal: offered on the top-down plan page |
| F10 | Attacks from behind with edge warnings (M3) | Phases F and G | Proposal: offered on each plan page |
| F11 | Fire budgets: each enemy carries a number of shots (M3) | Phases D and F | Already in the design's enemy format (`ammo`) |
| F13 | Bullet kinds by color: aimed, straight, splitting, seeking (M3) | Phases D and F | The design's sign-off list counts enemy-bullet kinds |
| F14 | Screen shake by distance, near-miss sound, readable invulnerability (M3) | Phase F | Proposal: part of the first sign-off's feel |
| F12 | Shot-down percent on the clear screen (M3) | Phase F | Proposal: shown on the CLEAR panel (the journal already counts it). What it pays waits for Phase L |
| F19 | Ground fortresses flown in passes (M5) | Phase G | Offered on the side-view stage's plan page: the HISTONE BUNKER is built in G |
| F21 | Boss parts that change the fight: weak point, loose part, hidden bonus (M5) | Phases G and I | Proposal: offered on each boss's plan page |
| F23 | Readable turret programs and scripted volleys (M5) | Every boss | Standing rule |
| F24 | PASSES bonus (M5) | Phase G | Proposal: offered on the side-view plan page if the bunker is flown in passes; what it pays waits for Phase L |
| F33 | Acetylated (gold) enemies: faster, fire more | Phase F | Proposal: offered on the top-down plan page as the theme's first enemy variant |
| F41 | Hand-written briefings | Phase J | Every mission has its own briefing, which also shows its enemies and its boss; Earth's two are written in Phase J |
| F45 | Mission cards: a typed title card at takeoff, a stats card on failure | Phase J | Proposal: offered with the takeoff and the FAILED panel |
| F58 | Distinct sounds per gun | Phase B | Proposal: Phase B's plan maps each sound the first stages need; the browser game shared three shot sounds |

### Phase L, right after the milestone

| ID | Idea | Note |
|---|---|---|
| P18 | The sun on the star base screens should spin like the planets | With the star map |
| F34 | Methylators, silencing a form, TET capsules | Decided: redesigned in Phase L |
| F40 | A beam that forces a form change instead of locking a form (Axelay) | Proposal: one of the options on the silencing page |
| F32 | Epigenetic memory: enemies adapt to a form used for most kills | Proposal: judged with the silencing redesign, since both push the player to change form |
| F6 | Supply raids: short repeatable money missions (M2) | Decided in outline: repeatable missions (patrol, repel a counter-attack) are Phase L |
| F5 | The economy rule: things to buy worth 70 to 80 percent of pay; hull prices about 30 percent | Open question O8 |
| F16 | More specials | Decided: more than one special comes in Phase L |
| F53 | Readable timers on lasting specials (blink before they end) | Proposal: a rule for any lasting special added in Phase L |
| F25 | NO DAMAGE bonus (M5) | Proposal: rewards are settled with the economy |
| F26 | Color chains (M5) | Proposal: as F25 |

### After the milestone, unscheduled

| ID | Idea | Note |
|---|---|---|
| P2 | A "life support" upgrade required for some biomes | Needs the shop and more planets |
| P5 | Carrier upgrades: better engines to reach other star systems | With F46 |
| P9 | Other battle modes that involve the carrier | "Repel a counter-attack" (Phase L) may cover part of it |
| P10 | Pilot attributes and skills with more depth, like D&D | The milestone has a simple pilot choice |
| P11 | Constellations in the star backdrops (Orion, the Big Dipper) | Cheap once the starfield exists; could move into Phase F if you want it early |
| P12 | Final boss as a DNA double-helix super battleship | The browser game built a helix fortress finale; the restart's finale is far off |
| P20 | Carrier probes that find planets and learn about missions | |
| P21b | Enemy boss carriers as big as or bigger than ours | A size rule for carrier bosses, when one is designed |
| P22 | A jukebox on the main menu | Cheap once several songs exist |
| F2 | Gun levels bought at markets (M4) | With the shop |
| F3 | Ordnance bought by the rack (M2) | With the shop |
| F4 | Barrier and escort modules (M2) | With the shop |
| F5b | Mk II and Mk III upgrade tiers (M2) | With the shop |
| F15 | More hulls and the gun ladder (M4) | Decided: hulls and guns grow per system. His ideas for later Guardian guns (2026-12-04): "lightning and deadfire missles", each fired from the nose and both arms |
| F17 | Pilot perks with a mechanic (M4) | The milestone's pilot choice is simple; perks need the shop and specials to act on |
| F18 | Unique art per hull (M4) | With F15 |
| F20 | The double-helix finale (M5) | With P12 |
| F22 | Second forms for bosses (M5) | The browser game kept first-galaxy bosses single-form |
| F27 | Gun challenges: a kill count per gun for a discount (M5) | Needs gun levels |
| F28 | Experience levels and passive skills | Whether the restart has levels at all is your call, later |
| F29 | Passive skill slots | With F28 |
| F31 | The Echo campaign: a harder second loop with recolored enemies and new patterns | With Hard mode |
| F35 | Branching paths with different rewards | M6 candidate |
| F36 | New mission kinds: escort, carrier defense, timed evacuation, stealth run, asteroid race | M6 candidate. Carrier defense overlaps "repel a counter-attack" |
| F38 | A bonus for reaching a boss at full shields | M6 candidate |
| F39 | Adjustable ship speed | M6 candidate. No free button on the pad |
| F42 | Risk contracts: optional modifiers for bonus pay | M6 candidate |
| F43 | Interceptors from every edge | M6 candidate |
| F44 | Threat markers that track | M6 candidate |
| F46 | Space carrier upgrades (jump drive, repair bay, deck guns, lab, paint shop) | With P5 |
| F47 | A card game on the star base | |
| F48 | A music theme per galaxy | The restart's unit is the system |
| F49 | The special as a charge meter (Arrow Flash) | |
| F50 | Planet reputation: discounts, rare stock, wingmen | |
| F51 | Short score-attack mode | |
| F52 | Save slots | The milestone has one save |
| F54 | Gun heat | |
| F55 | More late hulls: stealth, drone carrier, a prototype won from a boss | With F15 |
| F56 | Barrier variants, escort formations, wingmen that can be shot off (Gradius III, Thunder Force IV, 1942) | With F4 |
| F57 | Hard mode | Decided: derived from Normal once Normal is approved |
| F59 | Touch controls and their polish | Decided: Android comes after a release candidate |

### Dropped

| ID | Idea | Note |
|---|---|---|
| P4c | First-person base exploring | Decided |
| P6 | Overhead "commando" missions on foot | Decided |
| P7 | Side-scrolling on-foot pilot missions | Decided |
| P8 | Shop items and skills for on-foot missions | Decided |
| P13b | Exiting the ship for base exploring, rescue, assassination | Decided |
| P14 | Generational RPG | Decided |
| P15 | Pilots' lounge | Decided |
| P16 | Squadron mode | Decided |
| P17 | Pictures from the lounge as boss or station graphics | Decided (depends on the lounge) |
| F60 | Galaga-style formation stages, and the capture beam that belongs to them | Decided |
| F61 | Guns that level up with use (M1) | Decided: nothing is earned in flight |
| F62 | In-flight power-level pickups | Decided, by the same rule |
| F63 | Twin bosses | Decided (M5 interview) |
| F64 | Ordered locks | Decided (M5 interview) |
| F65 | Earning the special in flight | Decided (M5 interview) |
| F66 | Grazing | Decided (M5 interview) |
| F67 | Timed pickups | Decided (M5 interview) |
| F68 | Hidden secrets | Decided (M5 interview) |
| F69 | Collisions that cost a gun level | Decided (M5 interview) |
| F70 | "Frantic" boss parts | Decided (M5 interview) |
| F71 | Boss in a band; fair-homing changes; bosses that escape | Decided (M5 interview) |
| F72 | Signature moves per hull | Decided (dropped in M4) |
| F37 | Hazards: crushing ceilings, rotating walls, lava mazes | Proposal: drop. They are the terrain collisions and memorized routes you turned down with R-Type as the side-view model. A dam that breaks with its guns could return as a boss part |
| F30 | Checkpoints inside a stage | Proposal: drop. Missions are 3 to 5 minutes and a failure restarts at the briefing |
| F73 | Cloud saves | Proposal: drop. The game is offline with no network |
| F74 | The browser game's tuning notes: the "to revisit" lists of M2 to M5, the stats patch, its price tables, the rear rail gun | Proposal: reference only. The restart tunes from its own bot and your play |
| F75 | The 424 x 240 widescreen field, the three-galaxy map of 84 planets, saves from the browser game | Decided: the restart is 256 x 224, grows system by system, and reads no old saves |
