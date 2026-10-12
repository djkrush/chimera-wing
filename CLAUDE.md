# CLAUDE.md

Guidance for working on **Chimera Wing**, a Galaga / U.N. Squadron-style shooter with NES-style graphics,
written in plain browser JavaScript. `README.md` covers gameplay, controls and story. Read it before you
change how the game plays. `FUTURE.md` lists planned improvements; add ideas there.

## Running and testing

- There is no build step, no package manager, no bundler and no test suite. Open `index.html` in a browser.
- `index.html?stage=N` skips the title screen and drops into a planet's stronghold (`testLeg` in
  `campaign.js`): planet `ceil(N/2)` in `PLANETS` order, odd N = first leg, even N = the boss leg. E.g.
  2 = Earth's base, 4 = the Mars capital-ship flyover, 168 = the finale. `&hull=N`,
  `&passives=drone,rear`, `&fit=charge,swivel,rail` (one gun per form), `&mod=barrier2` (a module) and
  `&ord=missile2` (carry that ordnance) set up the ship. Test campaigns (`camp.test`) never save, all
  specials are owned, every gun and module is owned, 6 of each ordnance is stocked, and every mission
  on earlier planets counts as cleared.
- `index.html?touch` turns on the touch controls on a desktop; clicks act as taps.
- Serve the folder over HTTP (e.g. `python -m http.server`) for browser automation: extensions can't
  open `file://`. Browsers cache the scripts, so send `Cache-Control: no-store` or change port after edits.
- Scripted tests write to the real `localStorage` of that browser (`chimera.save`, `chimera.hi`).
  Remove what you added when you're done.
- An automated or background browser tab throttles `requestAnimationFrame`, so simulated key presses
  get missed. To script a test, step frames by hand from the console: `Input.update(); Game.update();`
  in a loop, holding keys with dispatched `keydown`/`keyup` events. Call `Game.draw(ctx)` to render.
- `M` mutes, `F` toggles fullscreen. Audio only starts after a key press or click (browser autoplay rules).
- To check a change, load the page and look at the browser console. A runtime error stops the loop,
  and all you see is a frozen canvas.

## Architecture

Scripts are plain globals loaded by `<script>` tags in `index.html`. **Load order matters**:

```
nes.js → snes.js → shipyard.js → faces.js → sprites.js → audio.js → input.js → game.js → bosses.js → capital.js → side.js
       → traffic.js → scenery.js → specials.js → weapons.js → arsenal.js → pilots.js → skills.js → world.js → campaign.js → starmap.js
       → starbase.js → carrier.js → story.js → tet.js → howto.js → touch.js → main.js
```

| Global | File | Role |
|---|---|---|
| `NES` | `js/nes.js` | 424×240 widescreen size (`NES.W/H`), base palette `NES.C`, shaded 5×7 bitmap font (`NES.text`), `NES.sprite`, draw helpers (`draw`, `drawRot`, `drawFlip`, `disc`, `box` (SNES window), `hilite`, `wrap`) |
| `SNES` | `js/snes.js` | 15-bit color and 5-shade `ramp`s, `bake` (shaded ASCII sprites), `glow`/`sphere`/`globe`, smooth `drawRot` with scaling, color math (`add`, `half`), HDMA-style `bands`, parallax `layer`/`scrollX`/`scrollY`, Mode 7 `texture`/`mode7` |
| `FACES` | `js/faces.js` | Character portraits (56×64), painted like SNES fighting-game select screens: shapes drawn in 40×48 units on a 4× canvas (materials with form lighting plus shadow/highlight shapes), reduced to pixels with hand-picked ramps and a silhouette outline, then eyes and glints stamped pixel by pixel. The pilots (`pilot()`) are front views in full flight gear with the mirror visor down over the eyes (helmet, visor, oxygen mask and hose); Mira and Voss are painted front-view faces (`frontNeck`/`frontHead`). `drawFace` frames them at 60×68; dialogue puts the frame in the widescreen margin left of the text box. |
| `YARD` | `js/shipyard.js` | Painter for the big pre-rendered machines (carrier, capital ships, ground fortresses): `sheet(w, h)` lays down materials at height levels (`rect`, `poly`, `ellipse`, `mirrorX`, `recolor`), `bake()` bevels, drop-shadows and outlines them; detail helpers `modules`, `plates`, `greebles`, `vent`, `turret`, `windows` |
| `SPR` | `js/sprites.js` | All pixel art as ASCII rows + color maps, baked at load time. Top-down sprites point **up** and the game rotates them. Side-mission sprites are **side profiles**, drawn unrotated. Each hull has its own Fighter; its Guardian and Battloid are the shared bodies with its head, shoulder armor and backpack stamped on (`hullParts`, `HULL_PARTS`). |
| `Sound` | `js/audio.js` | SNES-style (SPC700) sound: instruments are samples synthesized at start-up and BRR-encoded (`buildSamples`), played with ADSR, pan and one shared echo. `Sound.sfx(name)` (names in the `SFX` table), `Sound.playSong(Sound.SONGS.x)`. Sequencer notes are `"NOTE:LEN"` tokens in sixteenths, `A4+C5:2` chords, `inst@NOTE` to borrow an instrument; drum tracks use the kit letters. Songs are built bar by bar with `arrange(bpm, echo, sections, parts)`. The music takes its tempo, keys and harmony from Acen's 1992 records ("Trip II The Moon", "Obsessed II"), with our own melodies. |
| `Input` | `js/input.js` | Keyboard, gamepad and touch merged into abstract actions: `Input.pressed(a)`, `Input.just(a)`. Actions: `left right up down fire special transform prevForm start back form1-3`. Per-pad remaps live in `localStorage['chimera.padmap']`. Touch feeds `Input.setVirtual(a, on)` (held) and `Input.pulse(a)` (one frame). |
| `Touch` | `js/touch.js` | Touch controls (DOM overlay): floating joystick in flight, A/B/X/START buttons, taps elsewhere go to `Game.tap(x, y)`. On for Android/Samsung UAs, `?touch`, or the first touch. `Touch.on` switches `main.js` to fill-the-screen scaling. |
| world data | `js/world.js` | `GALAXIES` → systems → planets, flattened into `SYSTEMS`, `PLANETS` and the `*_BY_ID` maps. Also `MISSION_KINDS`, `MARKET_POOL`, `TERRAIN_PAL`, `seededRand`. Loads after `game.js` (uses `C`, `TAU`). |
| `Game` | `js/game.js` | One big singleton object: state machine, Galaga stages, player, enemies, bullets, collision, HUD and rendering |
| (mixins) | `js/bosses.js`, `js/capital.js`, `js/side.js`, `js/traffic.js`, `js/scenery.js`, `js/specials.js`, `js/weapons.js`, `js/arsenal.js`, `js/pilots.js`, `js/skills.js`, `js/campaign.js`, `js/starmap.js`, `js/starbase.js`, `js/carrier.js`, `js/story.js`, `js/tet.js`, `js/howto.js`, `js/touch.js` | Add methods to `Game` with `Object.assign(Game, {...})`. They must load after `game.js`. `Object.assign` copies a getter's *value*, so mixins use methods (e.g. `villain()`), not getters. |
| boot | `js/main.js` | Scales the canvas to whole-number sizes, sets global hotkeys, runs a **fixed 60 Hz** accumulator loop (`Input.update(); Game.update();` per tick, `Game.draw(ctx)` per frame) |

### Game state machine

`Game.state` is one of `title | howto | setup | pilot | travel | base | map | intro | hangar | sortie |
takeoff | play | clear | result | landing | debrief | learn | gameover`. `Game.update()` and `Game.draw()`
switch on it. Change state with `setState(s)`, which also resets `stateT`. `Game.paused` shows the
in-game menu over any state; START opens it on every screen past the title (so menus confirm with A,
not START). It offers RESUME, SKIP BRIEFING, SOUND, SHAKE (screen shake, saved in `chimera.opts`), ABORT MISSION, QUIT TO TITLE and EXIT GAME
(`exitGame()`: save, leave fullscreen, go back a page). `inMenu()` lists the full-screen menu states (no playfield; `draw()` sends
them to `drawMenuScreen`). While `inBase` is set, `intro`/`hangar` draw over the starbase (`drawInBase`).

Campaign flow (`campaign.js`):

```
NEW GAME → pilot → newCampaign() → travel → base (autosave)
base: MISSIONS → startMission(i) → intro (briefing) → hangar (guns and special) → sortie
  → startLeg(0) → takeoff → play → clear/result → legDone() → landing → afterLanding()
  → startLeg(1) ... (as many legs as the mission has; a stronghold's last leg has the boss)
  → missionComplete() → debrief → learn (one screen per pending choice) → base
      (finale: debrief → startEnding() → epilogue → startNewGamePlus() → travel → base)
base: STAR MAP → map (zoom levels) → travel → base      gameover / ABORT MISSION → missionFailed() → base
```

- **Where you are:** `camp.at` is the planet the carrier orbits. `planetHere()`, `systemDef()` and
  `galaxyDef()` resolve it (or the mission's planet during a mission). `arriveBase()` runs pending
  level-up choices first, then a galaxy's arrival briefing (`GALAXY_STORY`) on the first visit.
- **Missions** (`makeMission(P, i)`): `{ planet, mi, kind, legs: [{ type, boss }], leg }`. Kinds are in
  `MISSION_KINDS` (`world.js`); a leg type is `normal | challenge | side | raid | convoy | capital` (`raid`
  and `convoy` are side stages with `this.raid` / `this.convoy` set). Progress lives in
  `camp.cleared['planetId:missionIndex']`. `mi = -1` is the SUPPLY RAID contract a cleared planet offers
  (kind `convoy`, outside `P.missions`): full pay every time, `M.cargoCr` from cargo tanks
  (`cargoKill` in `side.js`), and it never writes to `cleared`.
- **Unlocking:** the campaign is linear in difficulty order, which is `PLANETS` order (galaxy, the
  system chain in `GALAXIES`, planet). `nextPlanet()` is the first planet not cleared; `planetOpen(P)` =
  cleared or next, so only one new planet is open at a time (old saves keep planets they cleared out of
  order; nothing else stays open). A planet's stronghold opens when its other missions are done
  (`missionOpen`). A system is secured when every planet is cleared (`systemSecured`); a system or galaxy
  is open while one of its planets is (`systemOpen`, `galaxyOpen`). `links` only draw the chain on the map.
- **Star map** (`starmap.js`): `mapUI = { level: 0 universe | 1 galaxy | 2 system, gal, sys, sel, zoom }`.
  `mapItems(level)` lists what can be picked; `tapMap` handles clicks and taps; travel plays on the
  smallest map level that shows both ends.
- **Level-ups** (`skills.js`): `gainLevels()` pushes `'passive'` on odd levels and, every third level, `'stat'` or
  `'passive'` in turn (never a special) into
  `camp.pending`; `openLearn()` shows them one by one (three random offers each) and ends in
  `leaveDebrief()`.

### Story (`js/story.js`)

- `CAST` lists the speakers: `mira` (the ally, aqua), `voss` (the villain, pink) and `echo` (the villain in
  the Echo campaign, magenta). `Game.villain()` picks Voss or the Echo from `camp.loop`.
- `PLANET_STORY[planetId]` holds a story planet's stronghold briefing. A page is `[speaker, text]`. Each
  says why we fight there and what the boss is. Every other mission gets a field briefing built by
  `planetBriefing(S, P, kind)`: Mira's `MISSION_LINES[kind]`, a science note from `FIELD_NOTES`, and a
  line from `VOSS_TAUNTS` (or `LOOP_TOPICS`/`ECHO_LINES` in the Echo campaign).
- `STORY_BEATS[n]` tells Voss's personal story. Beat `n` plays once, before the next briefing after
  `n` systems are secured, so it stays in order on any route. `GALAXY_STORY[galaxyId]` plays on the
  carrier's first arrival in a galaxy.
- `startBriefing(label, title, pages, done)` runs any sequence of pages in the `intro` state. Fire
  finishes the typing and then turns the page. The game menu's SKIP BRIEFING jumps to `done()`.
- In-game radio: `say(text, who = villain, queued = false)`. In `play` and `clear` a message **freezes the stage**
  (`radioHolds()`: `update()` only runs `updateRadioHold()`) until a fresh A or B press (or a tap) after 20 frames
  calls `nextRadio()`, so every message costs the player a pause: keep them few. With `queued`, the message waits in
  `radioQ` until the current one ends. `hint(key)` shows one of Mira's `HINTS` once per game.
- `VOSS` in `game.js` keeps the in-play radio barks (silenced, restored, boss phases, game over).

### Stage types

Each leg has an explicit type, set by `setupStage(type)`. A stronghold's planet `order` picks its pair:
`'vs'` = vertical approach (`normal`, or the planet's `approach`), then a `side` assault ending at a
ground fortress; `'sv'` = `side` approach (no boss), then a `capital` flyover. Other missions are a single
leg (`MISSION_KINDS`). `Game.legBoss` is true on a boss leg (side.js only adds the boss event then).
`Game.isSide` is a getter on `stageType`. `this.stage` is a difficulty number from `difficulty(boss)`:
it grows with the system's `tier` (its place in the galaxy chain) and the planet's place in its system,
like open-world zones. `hpMul()` makes enemies and bosses tougher in later galaxies.

- **Vertical stages:** squadrons in turn (`squads` from `squadCount()`: 2 on Earth, 3 on the next two planets,
  then 4; a capital approach flies 2; `nextSquadron()`), wave layouts (`buildNormalWaves`, `buildChallengeWaves`), spline flight paths
  (`PATH_DEFS` → `PATHS`), formation slots, dives, methylator beams. Between squadrons, `checkStageEnd` runs an
  intermission (`startIntermission`, `this.inter`) that waits for a called heavy to die or leave.
- **Traffic** (`traffic.js`, vertical `normal` legs): `buildTraffic(stage, squads)` lays a timeline of groups
  (`VTRAFFIC` kinds, gaps from `VBANDS` by difficulty band `vband()`: A 1-4, B 5-9, C 10-14, D 15+), plus red
  squadrons and which intermissions bring the HEAVY. `trafficTick()` sends the next group, but not while a
  squadron flies in (`squadFlyingIn()`), over `trafficCap()` planes, or with 30+ bullets in the air. Traffic
  planes have `state: 'traffic'`, `transit: true` and a `beh` (`cross`, `vee`, `red`, `climb`, `park`, `hold`,
  `flee`) run by `updateTraffic(e)`; they never take a slot, and `checkStageEnd` ignores them. A plane queued
  off screen is only culled after it has been `seen`. When a leg clears, traffic flees (`updateClear` still
  moves enemies; `enemyFire` only fires in `play`).
- **Fire budgets:** every plane carries `ammo` (`ENEMY[type].ammo`, gold planes 1.5×, `ammoFor()`); each bullet
  spends one (`spendAmmo`), and `formationFire` only picks planes with ammo. Bosses, capital ships and their
  turrets have none (`ammo` undefined).
- **Enemy bullets** carry a kind `k`: `aim` (red), `drop` (orange, straight back), `split` (yellow, bursts into
  three `aim` shards at 40 frames) and `seek` (violet, turns toward you for 90 frames), each with its art in
  `SPR.ebul` and glow in `EBUL_GLOW`. Make them with `eShot(x, y, vx, vy, k)` (or `enemyFire(e, k, n, gap)`,
  `spreadShot`, `ringShot`); `steerEnemyBullet()` (`weapons.js`) flies the newer kinds. `eBulRoom(k)` is the cap.
- **Feedback:** `this.warns` (`{ x, y, dir, t }`, `dir` = the angle the threat flies in at) draws a blinking
  `SPR.warnArrow` at a screen edge in both modes. `punch(amt, x, y)` shakes the playfield (not the HUD) by up to
  3 px, falling off with distance from the ship; `opts.shake` turns it off. `p.invMax` lets the ship draw
  see-through for the first two thirds of `p.invuln`, then blink. `nearMiss(e)` plays `SFX.whoosh` once per plane.
- **Shot-down %:** `this.tally` (`n` planes spawned, `k` destroyed) is reset per leg and counted in the spawn
  functions and `killEnemy`; `tallyLeg()` runs on entering `clear` (not for `capital` or `challenge` legs), pays
  points and `bonusCr`, sets `this.shotDown` for the banner and pushes the percent to `mission.shotDown` for the
  debrief. `legBonuses(passes, par)` adds the clear screen's NO DAMAGE (`legHurt` set in `hitPlayer`/`takeHit`)
  and PASSES lines (`this.legBonus`). `chainKill(e)` (from `killEnemy`) runs color chains (`this.chain`).
- **Side missions** (`side.js`): `initSide()` builds a timed event script. `updateSide()` spawns patterns
  (`migLine`, `migSwoop`, `migRear`, `bomber`, `sam`, `methyl`, `splitterLine`, `droneSwarm`,
  `armoredPair`, `boss`). Each enemy's `beh` field picks its movement in `updateSideEnemy`. Everything
  in a side mission is drawn in **side profile**: `drawShip(..., side)` uses `SPR.hulls[h].side`,
  `drawSideEnemy` uses `SPR.enemy[type].side` (facing left, flipped with `NES.drawFlip` when flying right),
  and the boss is a ground fortress drawn side-on.
- **Systems:** each system in `GALAXIES` (`world.js`) gives its planets, links, boss, capital, enemy
  `swap`s (`mixType`), extra `sideKinds`, `acetyl` bonus and securing `bonus`. Planets carry their
  side-mission colors (`sky`), map colors (`disc`), `terrain`, `missions`, `market` (upgrade keys) and
  `hulls` (their shipyard). Generated planets are `[name, terrain code]`; `seededRand(P.id)` fills in
  the rest, so they never change between runs (don't reorder them: saves key missions by planet id).
- **Ground fortresses** (`bosses.js`, side missions): built into the ground, never navy ships, and several
  screens long (`FORT_SIZE` by galaxy, a row of its own for the finale). `BOSSES[id]` picks a `style`
  (`BASE_STYLES`: citadel, foundry, nest; helix for Voss's Citadel), a palette, a `layout` flavor that
  reshapes the galaxy's target counts (`BASE_LAYOUTS`: turrets, launchers, elevators, radars, cores) and a
  `shield` rule (`turrets`, `launch`, `swapCore`, `swapTurret`). `fortBays` spreads the kinds along the
  length; the style paints each bay and returns its target `slot` and structure `box`, and is painted a
  second time with `wreck` set (rubble in every bay) for `A.wreck`, which shows through a bay once its
  target falls (`drawTopple` tips the old structure into it). The fortress lives in scroll coordinates
  (`B.wx`; the scroll slows to `scrollSpeed()` 1 over it), so it stays on the terrain. When its far end
  passes with targets left, the ship turns 180 degrees (`startTurn`/`updateTurn`, `p.turnT`) and it comes
  round again (`B.pass`), flown the other way. A reversed pass keeps the game logic flying right and
  mirrors the playfield instead: `this.mirror` flips everything `drawWorld` draws after the backdrop (which
  runs backward on `bgScroll`), swaps left and right on the stick, and `mirrorActors()` mirrors everything in
  flight once so nothing jumps. The fortress itself is mirrored in game x (`B.flip`: parts at `len - sx`, its
  painting flipped about its middle) so it keeps its true facing. Text in the playfield goes through
  `fieldText()`. Winning on a reversed pass turns the ship back before the landing. Only on-screen parts fire or can be hit (`bossLive()`). Elevators lift planes
  (`q.lift`, then `bossLaunch`). Win = every target dead. The fortress is scenery: shots pass through it
  and the ship can fly over the whole screen. `FORT_TALL` gives a style a taller sheet (the helix towers).
- **Boss programs, reactions and second forms** (`bosses.js`, shared with `capital.js`): guns fire by
  `PROGRAMS` (fixed volleys on a cycle off the boss clock, rippling by `q.idx`; `runProgram`, `fortAct`),
  never random cooldowns. `REACTIONS[style]` gives `weak` (a radar guards a hatch, `addHatch`) and `loose`
  (a dead turret's gun drifts at you; `heldFire` silences guns within 120 px); `partReacts` runs them and
  the radar's hidden gold chips. These live in the boss's `bonus` list (`bonusLive`, `bonusHitTest`,
  `damageBonus`, kind `b` in `allTargets`), never count toward the win, and pay points only. From the
  Magellanic Cloud on, `sealForm2` seals the cores and adds inner guns (`q.sealed`, unhittable and silent);
  `openForm2` opens them when everything else is down (`B.form`).
- **Homing missiles** re-check `targetable()` every frame, so they drop targets that die, leave the
  screen, get shielded or are removed. New target kinds must be added to `findTarget`/`targetable`.
- **Capital ships** (`capital.js`, vertical boss): a `capital` leg starts as a `normal` leg with `capLeg` set (two
  squadrons and traffic, no heavy); when they're gone `approachDone()` calls the ship in and `capitalArrives()`
  switches `stageType` to `capital` 2 seconds later. Voss's intro plays during the first zoom.
  `CAPITALS[id]` sets the hull `style` (`CAP_STYLES`:
  battleship, destroyer, carrier, twin), size, palette and target counts. The style paints the hull and
  returns target slots. The ship is drawn with a transform (`placeCapital`: center, angle, scale) through
  three phases: `zoom` (it grows from far away to full size), `pass` (it scrolls under you; only now can
  targets be hit) and, when a pass ends with targets left, `spin` (seen from far away, it turns 180
  degrees) before the next zoom. `capitalToScreen(lx, ly)` maps hull coordinates to the screen. Every ship carries one `radar` target (the
  hidden bonus, and the guard of a `weak` hatch) and runs the same programs, reactions and second forms.
  Specials and homing missiles reach its targets through `capitalOnScreen()`/`damageCapTarget()`.
  The planet's `boss`/`capital` field or the system's picks the id.
- **Carrier** (`carrier.js`): drawn to scale with the ship (`CAR`: a 360×720 top view, a 580-wide side
  profile). `startTakeoff()` lifts the ship on the deck elevator and catapults it off the bow while the
  camera follows; `startLanding()` brings the carrier in stern first, the ship touches down on the wires,
  rolls out to the elevator and is lowered. `this.carrier` is drawn by `drawWorld` while it exists.
- **Widescreen layout:** gameplay uses the whole 424-wide screen (`W`, center `CX`). Menus, dialogue and
  banners are 256-wide layouts drawn in a centered panel: `panel(ctx, fn)` translates by `OX`. Backdrops
  (title, starbase, galaxy map, sortie) span the full width.
- **`orient(x, y)`** turns a vertical-stage direction (up = forward) into the current orientation.
  Use it in code shared by both modes so that code doesn't need separate vertical and side branches.

### Key data tables (at the top of `game.js`)

- `FORMS`: the player's three forms (speed, hitbox). Every form flies in all four directions; `p.tilt`
  eases toward the stick and `drawShip(..., tilt)` shows bank frames (vertical, `SPR.hulls[h].top.bankR/bankL`)
  or pitch steps (side). The Battloid's engine glow comes from its feet. What each form fires is a
  gun part on the **gun ladder** (FUTURE.md, M4): every gun has one `form` and a `rung`, and
  `HULLS[h].fit[f]` = `[start, upgrade]` (the CHIMERA's upgrades are `null`); each hull starts with the
  upgrades of the rung below. `fittedGun(form)` reads `camp.fit[hull]` and falls back to the start gun;
  `hullGuns(h, f)` = the two that are owned (`canMount` = in `fit`). Buying a hull adds its start guns
  (`startGuns(h)`). `HULLS[h].form[f]` is the hull's damage multiplier in that form. Gun levels are
  **bought**, never earned in flight: `gunLevel(id)` reads `camp.gunLv[id]` (1 to 5, the market's GUN
  LEVELS page in `starbase.js`), and `fireWeapon()` reads the level. Gun challenges: `killEnemy` credits a kill
  to the fitted gun of the shot's form (`gunKill`, `camp.gunKills`); at `gunGoal(id)` the challenge is done
  (`challengeDone`) and `gunLevelPrice` takes 25% off. `triggerGun()` runs every frame
  (charge meter `p.charge`, swivel angle `p.swivel`; the hyper beam, thunder sword and lightning lock have
  their own `triggerHyper/Sword/Lock`) and calls `fireWeapon()`; it, `updateBullets()`, `steerBullet()`,
  `drawPlayerBullet()` and `drawGunFx()` (chain lightning, locks, charge glows) live in `weapons.js`;
  `collide()` calls `bulletHits(b, e)` there (piercing shots carry `pierce` and a `hit` list; wide ones a
  `rad`; `bulletEnd(b)` bursts bombs, rockets, shells, clusters and charge balls). Bullets with `noHit`
  skip `collide()` and hit in their own way: `zone` bullets (flak clouds, grenade fires) tick damage
  through `zoneTick()`, lobbed mortars burst on a fuse, the sword cuts along its blade. `allTargets()`,
  `damageAny()` and `blastAt()` reach planes, boss parts and capital targets alike. `noCopy` keeps a
  shot from being copied by the Wingman and the option trail.
- `ENEMY`: enemy types (hp, points `[formation, diving]` (gold doubles them), hit radius, `ammo`). Planes get their hp
  from `enemyHp(base)` (`hpMul()` times `ENEMY_HP`, the one tuning knob, in half points). A new enemy type needs an entry
  here, top-down **and** side-profile art in `ENEMY_DEFS` (`sprites.js`; each is baked `normal`, `acetyl`, `red`, `dmg` and `white`), and an hp in `spawnSideEnemy`.
- `VOSS`: Dr. Voss's in-play radio lines. The briefings and stage titles are in `story.js`.
- `SPECIALS` (in `specials.js`, `SPECIAL_IDX` maps id to index): special weapons, tied to hulls like guns.
  `HULLS[h].sp` = `[start, bought]`: buying a hull adds its start special to `camp.specs`, markets sell the
  bought ones on every market's SPECIALS page (`SPECIAL_SHOP` and `specialRung` in `pilots.js`, `specialRow`/`specialGate`/`buySpecial` in
  `starbase.js`), and `hullSpecials()` is what the hull can fly. Levels never teach specials. The hangar (`hangarRowIds()`:
  0-2 guns, 3 SPECIAL, 4 MODULE; `hangarRow` indexes that list, `hangarChange(dir)`, `tapHangar`) opens
  before every sortie. The SPECIAL row (`specialOptions()`) lists the hull's owned specials, then stocked ordnance;
  it and the MODULE row hide while empty. `this.special` is `{ idx, ammo, cd }` or `{ ord, ammo, cd }`.
  A special's ammo = `specialAmmo()`, refilled at every takeoff; ordnance isn't. Lasting ones keep timers
  (`chronoT`, `empT`, `reflectT`, `podT`, `hyperT`, `grav`) reset by `clearSpecialFx()`;
  `specialCollide()` runs their effects on bullets and planes.
- `ORDNANCE` and `MODULES` (in `arsenal.js`): ordnance is bought by the rack into `camp.ord[id]`, fired
  through `useSpecial()` → `useOrdnance()`, loaded at launch up to its `carry` limit (`launchHangar`) and
  given back by `returnOrdnance()` in `missionComplete` (a failed mission loses it). `hulls` limits who
  carries it (`ordAllowed`); `ordCarry(id)` is the carry limit, one rack more for DRAC. Modules are owned in `camp.mods` and fitted as `camp.mod` (`fittedModule()`);
  `setupModule()` (in `setupStage`) refills `barrier` and the side fighters, `takeHit()` spends the
  barrier first, and `updateModule`/`moduleCollide`/`drawModule` run next to the passives. The option
  trail copies shots in `shoot()` (`moduleCopy`); escort copies carry `copy: true` and don't count
  toward a gun's on-screen cap.
- `PASSIVES` (in `skills.js`): always-on skills, learned at odd levels (`hasPassive(id)`). In-flight
  ones run in `updatePassives()`; others hook in where they act (`takeHit`, `silenceForm`, `battMax`,
  `maxShields`, `specialAmmo`, rewards, `tet.js`). Per-leg flags reset in `resetPassives()`.
- `PILOTS` and `HULLS` (in `pilots.js`): `statOf(key)` = pilot + hull + the hull's market upgrades
  (`camp.up['key@hull']`, `upKey()` in `starbase.js`) + `camp.train` (a point at levels 3, 9, 15...; the
  bonus every third level alternates a stat point and an extra passive, `gainLevels()`), capped per
  stat at `STAT_CAP` (8 / 8 / 5). `gunPower(form)` = `(1 + weapons) / 4` times the
  hull's form multiplier and the form's gun upgrade; `speedMul()` = hull speed and engine upgrades.
  There are no lives: `Game.shields` soaks hits through `takeHit()`, one more hit at 0 fails the
  mission, and shields refill to `maxShields()` in `setupStage`. Pilot perks are mechanics keyed by
  `PILOTS[i].perkId` (`hasPerk(id)`): `levels` (MAVERICK: gun levels 25% off), `recharge` (TURTLE: 600
  frames without a hit restore a shield, `quietT`) and `rack` (DRAC: `ordCarry`).
- `LEVELS` (in `campaign.js`), `UPGRADES`, `PRICE` and `upgradePrice` (in `starbase.js`; `camp.up[key]`
  counts purchases). Mk II / Mk III entries (`engine2`, `engine3`, ... from `MK_KEYS` in `world.js`)
  have `of` and `mk`, cost `PRICE.mk` times the base, need the tier below maxed (`mkNeeds`), and
  `upLevel(key)` adds them to Mk I. `marketGal(key)` (`world.js`) says which galaxy first sells a
  market entry (guns, modules, Mk tiers). Guns cost `GUN_PRICE[rung]`; levels cost `GUN_LV_MUL[n]` times
  that (rung 0 from 1,000) and LV4 / LV5 need the galaxy in `GUN_LV_GAL` (`gunLevelGate`).
- `Game.camp` is the whole saved campaign (`v: 7`: pilot, hull, owned hulls, `up`, `train`, money, xp,
  level, `specs` (specials owned), `passives`, `pending` choices, `cleared` missions, `at` planet, `seen`
  galaxies, loop, story beats, score, `guns` owned, `fit[hull]`, `gunLv[id]`, `ord` (ordnance stock),
  `ordLast` (last ordnance fitted), `mods` and `mod` (modules owned and fitted), and `gunKills[id]` (gun challenges)). It is saved as JSON in `localStorage['chimera.save']` by
  `saveCampaign()` whenever the carrier docks, you buy something or you launch from the hangar.
  `continueCampaign()` migrates step by step: `migrateSave()` (v1 → v2), `migrateV2()` (v2 → v3),
  `migrateV3()` (v3 → v4), then `migrateV4()` (v4 → v5: earned gun XP becomes bought levels at the old
  thresholds, owned hulls' start guns are added, and fits the ladder doesn't allow go back to the start gun),
  then `migrateV5()` (v5 → v6: specials learned at level-ups are dropped; owned hulls' start specials are owned),
  then `migrateV6()` (v6 → v7: gun challenge counts start at zero).
- Pickups (`tet.js`): `this.pickups` entries have a `kind`. `tet`: acetylated kills may drop one (`dropTet`); collecting
  it restores a silenced form. `cell`: the red squadron's shield cell (`dropCell`, `collectCell`). `chip`: a boss
  radar's gold (`collectChip`); pickups with a `life` blink, then vanish.

## Conventions

- **Stay SNES-authentic.** The screen is 424×240 (16:9 at the SNES's 240 lines). Colors are 15-bit (use
  `SNES.rgb`/`mix`/`ramp`); shade with 5-step ramps and banded glows, never smooth gradients or
  anti-aliasing. Round coordinates to whole pixels. Rotation and scaling (`SNES.drawRot`, transforms)
  and color math (`SNES.add`, `SNES.half`) are fine, as on the SNES.
- **Art direction:** Robotech is the reference for portraits (anime cel style) and for our ships and the
  enemies; Truxton for the mechanical detail of ships, turrets and tanks; Space Battleship Yamato and Star
  Destroyers for the capital ships; side bosses are ground fortresses (walls, bunkers, domes dug into
  hills), never ships. Every enemy is a machine (no animals, fish or bugs).
- **All timing counts frames at 60 Hz** (e.g. `300` = 5 seconds). Don't use `Date`/`performance.now()` for game logic.
- **The font is uppercase only** and has a limited character set (see `FONT` in `nes.js`). A character
  that isn't in it is silently skipped (so no `&`, `;` or `*`). Wrap long lines with `NES.wrap(str, n)`.
  Dialogue wraps at 25 characters: a briefing page holds 6 lines and a radio message 3. Longer text
  is cut off without any warning, so count the wrapped lines. Screen text at x=8 fits about 30 characters.
- Sprites are ASCII grids: `.` is transparent, and every other character looks up a color in a map.
  Draw top-down sprites pointing up. Side-mission art is a separate side profile: the player's points
  right, enemies' point left. Don't rotate a top-down sprite for a side mission.
- Every file starts with `'use strict';`. Shared helpers in `game.js` (`rand`, `randi`, `pick`, `clamp`,
  `angDiff`, `TAU`, `C`, `W`, `H`, `CX`, `OX`) are globals and available to the files loaded after it.
- Keep the style: short methods on `Game`, compact one-line statements, and brief comments that explain *why*.
- Wrap all `localStorage` access in try/catch (keys: `chimera.hi`, `chimera.padmap`, `chimera.save`, `chimera.opts`).
  If you change the shape of `Game.camp`, bump its `v` and handle old saves in `continueCampaign`.
- Keep the game playable with only a D-pad, A, B, Select and Start (NES-style pads), and with touch
  (joystick, A, B, X, START and taps). Put keyboard-only extras (like `back`) on top of that; don't make
  them required. New menus should accept taps: add a case to `Game.tap` (`touch.js`).
- Theme: the enemies, mechanics and story are built on real epigenetics (methylation, acetylation, histones,
  TET enzymes, imprinting and so on). The villain can be evil, but her science has to be right: check every
  fact you add, and don't invent biology (no "aggression genes").

## Adding things (quick recipes)

- **New sound effect:** add an entry to `SFX` in `audio.js` (voices from the `INST` sample bank), then call `Sound.sfx('name')`.
- **New instrument:** synthesize it in `buildSamples()` and `add(name, data, f0, loop, env)`; looped
  samples need whole-number Hz over their length so the loop is seamless.
- **New special weapon:** add it to `SPECIALS`, handle its `id` in `useSpecial()` (plus `updateSpecial`/
  `drawSpecialFx`/`specialCollide`/`clearSpecialFx` if it lasts over time), add an icon to
  `SPR.specialIcons` at the same index, and put it in a hull's `sp` (as the bought one to sell it).
- **New passive skill:** add it to `PASSIVES` (`skills.js`) and check `hasPassive('id')` where it acts.
- **New gun:** add it to `GUNS` (`weapons.js`: `form`, `rung` (its price and galaxy follow from it), two
  `desc` lines, four `lv` effects of 18 characters or fewer), put it in a hull's `fit`, and add a `case`
  in `fireWeapon()` that reads the level `L` (and `gunCap()` if it fires more per shot); give new bullet
  kinds flight in `steerBullet()`, art in `drawPlayerBullet()` (keep the form's color family: Fighter
  white and yellow, Guardian aqua and green, Battloid orange and red) and a picture in `howArtGun`.
  Anything that seeks or hits outside `collide()` should use `allTargets()`/`damageAny()`. Markets pick
  it up from `MARKET_POOL` automatically. A market's rows come from `marketStock(P)` (`starbase.js`): the
  planet's general stock, the hull bonuses, and every gun for an owned hull; parts for hulls you don't own
  (its own gun picks, the SPECIALS and ORDNANCE pages) only show once `ownsAllParts(gi)`.
- **New market upgrade:** add it to `UPGRADES` (`starbase.js`) and `MARKET_POOL` (`world.js`), then read
  `upLevel('key')` where it acts. Add its key to `MK_KEYS` to give it Mk II and Mk III tiers.
- **New ordnance:** add it to `ORDNANCE` (`arsenal.js`: `family`, `uses` per rack, `carry`, `price`,
  `gal`, `hulls`, a `desc` of 26 characters or fewer) and handle a new `family` in `useOrdnance()` with an
  icon in `SPR.ordIcons`. The ORDNANCE page and the hangar pick it up by themselves.
- **New module:** add it to `MODULES` (`arsenal.js`) and give its `kind`/`id` effects in
  `setupModule`, `updateModule`, `moduleCollide` and `drawModule`. Markets draw `mod:<id>` from
  `MARKET_POOL` by its `gal`.
- **New traffic group:** add a kind to `VTRAFFIC` (`traffic.js`: `types`, `count`, `gap`, `band`, `weight`) and a
  `case` in `spawnTraffic` that places its planes with `trafficPlane(type, x, y, beh, extra)`; give a new `beh` a
  case in `updateTraffic`. A group that comes from an edge should push `this.warns` first. Set pieces placed by
  hand (like `redline`) take `weight: 0` and are spliced into the timeline in `buildTraffic`.
- **New enemy bullet kind:** add art to `SPR.ebul`, a glow pair to `EBUL_GLOW`, a speed in `enemyFire` and its
  flight in `steerEnemyBullet`; add it to the HOW TO bullet list.
- **New side-mission pattern:** add a `case` to `spawnSidePattern`, add it to the `kinds` list in `initSide`,
  and add a `beh` case in `updateSideEnemy` if it needs new movement.
- **New story beat:** edit `PLANET_STORY` (per planet), `STORY_BEATS` (Voss's arc) or
  `LOOP_TOPICS`/`ECHO_LINES` (Echo campaign) in `story.js`. For a one-off radio tip, add it to `HINTS`
  and call `this.hint('key')` where it happens.
- **New planet:** add `['NAME', 'terrain code']` to a system's `planets` in `world.js` (a generated
  planet), or a full object (id, name, terrain, `sky`, `disc`, optional `order`, `approach`, `boss`,
  `capital`, `missions`, `market`, `hulls`, `ring`) with a stronghold briefing in `PLANET_STORY`. At most
  ten planets per system. Add new planets at the end of a list: `?stage=N` counts them in order.
- **New system:** add it to a galaxy's `systems` with `x/y` on the galaxy map and `links` in **both**
  directions. The galaxy's first system is its entry point.
- **New galaxy:** add it to `GALAXIES` with `x/y` on the universe map, `col` and `arms` colors.
- **Text length:** briefing pages wrap at 25 characters, 6 lines; radio lines and boss intros 3 lines.
  Mission lines are built from planet and boss names, so check long names against `MISSION_LINES`.
- **New fortress:** add an entry to `BOSSES` (name, `style`, `pal`, `layout`, `shield`, `launch`, `hp`,
  intro), plus a layout to `BASE_LAYOUTS`, a style to `BASE_STYLES` (with its `wreck` rubble) or a rule to
  `updateBossShields` if needed.
- **New capital ship:** add an entry to `CAPITALS` (name, `style`, size, palette, target counts, `launch`
  type, intro). A new `CAP_STYLES` hull must return at least as many slots as the ship mounts.
- **New hull:** add it to `HULLS` at the end (`pilots.js`, with `rung`, `fit`, `sp` and `form`; saves store
  the index), a Fighter (top-down and side rows) and a `HULL_PARTS` entry (head, shoulder, pack) in
  `sprites.js` with a `HULL_ART` row at the same index, and give it a shipyard in
  `SHIPYARDS` (`world.js`: planet id to hull index; it fills each planet's `hulls`). Its Guardian and Battloid come from `hullParts()`, which
  stamps the parts onto the shared bodies (add a style to `PARTS` for a new look).
- **HOW TO PLAY** (`howto.js`): an illustrated FAQ. `howPages()` builds the topics and pages once:
  `page(q, paragraphs, art)` or `list(q, items, art)` (lists come from the game's tables and split over
  pages by height). Each `art(ctx, x, y, hi)` draws in the left pane, centered on x, y; on lists `hi` is
  the lit row. A page that runs too long logs `HOWTO page too long` to the console. When you add a gun,
  special, passive, upgrade, hull or enemy, its list updates by itself; new mechanics need a page.
- **New system in its own file:** use the `Object.assign(Game, {...})` mixin pattern and add a
  `<script>` tag after `game.js` in `index.html`.

## Repo notes

- Work happens on `main`.
- `.gitignore` ignores `node_modules/` and OS junk files. If you add npm tooling (a linter, a local
  server), keep the game runnable straight from `index.html`.
