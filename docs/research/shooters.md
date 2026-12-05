# What other shooters do

What earlier sessions learned from other shooters, carried over from `legacy/FUTURE.md` so it is not buried in
`legacy/`. **Before a stage or boss is planned, read the sections for its model game and name on the plan page
which ideas from which games it uses.** Where the notes do not cover the model game, research it first and add
a section.

The "Owner" column records what Matt decided about an idea in the browser game. **Kept** means he kept it there
(the M5 interview of 2026-10-11, or by shipping it); it is evidence of his taste, not a decision that the
restart has it. Where each idea stands in the restart is in `docs/roadmap.md`.

## Sources

- **GameFAQs guides:** U.N. Squadron (SNES), Carrier Air Wing (arcade), Gradius III (SNES), Axelay (SNES),
  Thunder Force IV (Genesis), Radiant Silvergun (Saturn), R-Type III (SNES), Darius Twin (SNES), Strikers 1945 II
  (PlayStation).
- **Source code of two 1942 remakes:** [kavros/1942-Arcade-Game](https://github.com/kavros/1942-Arcade-Game),
  [theonlyrao/1942](https://github.com/theonlyrao/1942).
- **Source code of three small open-source shooters:**
  [Typhoon Force: Storm Fighter](https://frost-dev.itch.io/typhoon-force) (LÖVE, Lua),
  [SUPERCRUISE](https://github.com/Awcmon/SUPERCRUISE) (C++),
  [Astral Shooter](https://github.com/ThatOneGuy2664/Astral-Shooter) (Phaser).
- **Reviews and wikis:** Gley Lancer, Batsugun, Steel Empire, Zanac, Super Aleste, Arrow Flash, DoDonPachi.
- **1943 (researched 2026-12-04):** read in full: [Wikipedia](https://en.wikipedia.org/wiki/1943:_The_Battle_of_Midway),
  [arcade-history](https://www.arcade-history.com/game/7/1943-midway-kaisen),
  [Hardcore Gaming 101](https://www.hardcoregaming101.net/1943-the-battle-of-midway/amp/),
  [The Game Hoard](https://thegamehoard.com/2026/02/26/1943-the-battle-of-midway-arcade/), HonestGamers
  ([arcade](https://www.honestgamers.com/5000/arcade/1943-the-battle-of-midway/review.html),
  [NES](http://www.honestgamers.com/6997/nes/1943-the-battle-of-midway/review.html)),
  [Retro Arcade Memories](https://retroarcadememories.wordpress.com/arcade-games-reviews/1943-the-battle-of-midway/).
  Through search extracts only (the sites refuse automated readers): StrategyWiki's Gameplay, Items and
  Walkthrough pages, the Shmups Wiki page.
  The board itself: [fredrequin/fpga_1943](https://github.com/fredrequin/fpga_1943), the owner's link (2026-12-04),
  a copy in `C:\Projects\1943` outside the repository: the arcade hardware rebuilt in Verilog (GPL v3). It runs the
  original ROMs, which it does not include, so it holds no waves, boss programs or rules.

- **U.N. Squadron and Carrier Air Wing (researched 2026-12-05, for Phase G):** read in full: the Area 88 FAQ and
  plane notes at stevethefish.net ([FAQ](https://www.stevethefish.net/superfamicom/area88/un_squad.txt),
  [planes](https://www.stevethefish.net/superfamicom/area88/area88.htm)),
  [RF Generation](https://www.rfgeneration.com/news/un-squadron/Unloved-22-UN-Squadron-1552.php), HonestGamers
  ([one](https://www.honestgamers.com/630/snes/un-squadron/review.html),
  [two](https://www.honestgamers.com/1800/snes/u-n-squadron/review.html),
  [Carrier Air Wing](https://www.honestgamers.com/15441/arcade/carrier-air-wing/review.html)),
  [Nintendo Life](https://nintendolife.com/reviews/snes/u_n_squadron),
  [Playing With Super Power](http://playingwithsuperpower.com/u-n-squadron-review/),
  [TASVideos](https://tasvideos.org/1736S), arcade-museum.com, Wikipedia. Through search extracts only:
  StrategyWiki, GameFAQs, Giant Bomb, TV Tropes, the Fandom wikis (they refuse automated readers). Hardcore
  Gaming 101 was down. The Cutting Room Floor's page returned only text addressed to AI agents; nothing from it
  is used.

## Not yet researched

| Game | Needed for | When |
|---|---|---|
| Gyruss | Ring mode | Before Phase H's plan |
| Afterburner | Behind-the-ship mode | Before Phase H's plan |

## Idea catalog

### Top-down stages (1942 and its remakes, Typhoon Force, SUPERCRUISE)

| Idea | From | What it is | Owner |
|---|---|---|---|
| Traffic in three weight classes | kavros 1942 | Small planes cross in groups; a mid-weight gunship; a heavy that lingers | Kept (M3) |
| Enemies that stay and keep shooting | 1942 | Some planes stay on screen, take more hits and fire the whole time, so they are the target for focused fire or the special | Kept (M3; playtest note 26) |
| Gunship mini-boss that can leave | kavros 1942 | A tougher plane that flies off if not killed in time | Kept (M3) |
| Red squadron bonus | 1942 | Shoot down a whole marked group for a reward | Kept (M3) |
| Attacks from behind, with a warning | 1942 | Planes enter from the bottom edge; an arrow blinks at the edge first | Kept (M3) |
| Fire budgets | kavros 1942 | Each plane carries a fixed number of shots, so a passive player is not buried | Kept (M3) |
| Shot-down percent | 1942 | The clear screen counts planes shot down against planes that came | Kept (M3) |
| Bullet kinds by color | Typhoon Force | A bullet's color says what it does: aimed, straight, splitting, seeking | Kept (M3) |
| Park-and-snipe plane | kavros 1942 | Flies in, parks, fires bursts, leaves | Kept (M3) |
| Screen shake by distance; near-miss sound | SUPERCRUISE | Shake falls off with distance from the ship; a whoosh when a plane just misses | Kept (M3) |
| Readable invulnerability | Typhoon Force | The ship is see-through, then blinks, as the spell runs out | Kept (M3) |
| Scripted volleys per enemy | Typhoon Force | Each type lists the ticks it fires on (200, 210, 220, then 650, 660, 670); a group staggers by an offset per member | Kept for bosses (M5) |
| Fair homing for divers | kavros 1942 | Divers pick a path from where the player is, with a dead zone, and stop steering and shooting when close | Dropped (M5): already fair |
| Boss in a band | theonlyrao 1942 | A free-flying boss picks a new heading every 75 frames inside a band at the top | Dropped (M5): capital ships are the top-down boss |
| Interceptors from every edge | SUPERCRUISE | Fast enemies from all four sides that turn slowly, so the fastest overshoot; points by speed | Not interviewed |
| Threat markers that track | SUPERCRUISE | Each approaching enemy's line is shown on the screen border, yellow far, red near | Not interviewed |
| Gun heat | SUPERCRUISE | Shots add heat, heat bleeds off, the gun locks at the top | Not built (left out of M4) |
| Readable timers for specials | Typhoon Force, Astral Shooter | A lasting effect blinks before it runs out | Not interviewed |
| Mission cards | SUPERCRUISE | A typed title card at takeoff (place, time, mission); a card with kills and time on failure | Not interviewed |

### 1943: The Battle of Midway (arcade 1987; NES 1988; 1943 Kai 1988)

The model for the top-down stage and, in Phase I, the battleship. Every row is from the sources above. **Not
found in any text source, and so not claimed here:** how a ship's turrets fire (aimed or spread, how often),
whether the screen scrolls along the hull or holds, how the dive looks, and where the arcade HUD puts score, weapon
time and the boss's percent. Those need a longplay watched by the owner or a later session; the stage plan takes
its turret programs from the browser game and the catalog's "readable turret programs" instead.

| Idea | What it is | For us |
|---|---|---|
| A stage in two halves | An air half against planes (about a minute and a half on the NES), then a dive to the fleet: one to six escort ships, then the capital ship. Sixteen stages, about 3 to 4 minutes each; eleven end at a ship, five at a big bomber or bomber squadron | The shape of a boss mission: the fight toward the boss, then the boss, in one mode. Escorts are a Phase I question |
| The target is seen before the dive | Small ships show far below during the air half; one can be shot just before the dive for a bonus | The boss can be shown before it can be fought (the browser game's zoom-in did this) |
| Three sizes of plane | Small planes fly in all directions; medium planes fly slowly; large planes take many hits, and one kind fires a fan while another launches two fighters | The same three weight classes as the 1942 rows; "large plane that launches fighters" is new |
| Planes from every side | Planes enter from several directions, some from behind | With the edge warning the owner kept |
| Red formations are the only drops | A whole red formation destroyed drops a pickup; shooting the pickup cycles what it is | **Not taken:** nothing is earned in flight. The red squadron can still pay points |
| A ship is parts | Side guns, flak, launch bays and bridge guns are destroyed one by one; some ships slide left and right so kills cannot be lined up | The boss format: a parent with child targets; a boss that moves across |
| The bridge is the last piece | At 100 percent the bridge bursts into four pieces that can be shot for points | The core as the finishing part. Shootable wreckage is a Phase I offer |
| Engines as the weak points | The heavy bomber Ayako is destroyed by shooting its engines | A boss whose parts are not all guns |
| Destruction percent with a pass mark | 70 percent of the targets must be destroyed; under it, the boss half is flown again, and a second failure lets the player through. The clear bonus pays by percent | **Changed:** the owner's rule is that bosses never escape, so there is no pass mark; the percent survives as shot-down percent on the CLEAR panel |
| Planes keep coming over the ship | Traffic continues during the ship fight | **A known weak spot:** reviewers say it dilutes the ship fight. Keep the boss fight to the boss, or to a few launched planes |
| One bar is life, fuel and special | Energy drains with time, drops a lot on a hit (more for bigger things), and pays for the special (8 for lightning or tsunami, 4 for the bullet-clearing cyclone); a special cannot kill the player | **Not taken:** shields and two bombs are the owner's. Worth knowing: the bullet-clearing special is the cheap one |
| Weapons on one timer | Shotgun (short, wide, stops bullets), 3-way, auto, super shell, laser; about 20 seconds a pickup, 64 at most, then back to the machine gun | **Not taken** (nothing earned in flight). The shotgun and 3-way are already the Battloid's and Guardian's |
| The loop and side fighters | A dodge that makes the plane untouchable; two wingmen lost to a few hits | Dropped in the browser game (M4) and kept as a module there (M2); no change |
| NES: permanent stats | Five stats raised with points found in stages | **Not taken:** against "nothing is earned in flight" |

**What reviewers say.** Praise: a bar instead of one-hit deaths "supports risky, desperate play"; the boss kill
requirement makes the player attack and not only dodge; ships that "explode in stages" and "have patterns that must
be read" are the highlight. Criticism: too long and repetitive (ships look alike, stages repeat from the seventh;
1943 Kai was cut to ten); late stages fill the screen with too little room; too many planes during ship fights;
the base fire rate needs mashing on the NES (every gun of ours fires held).

**What the board could draw** (from the Verilog of fpga_1943; file names are that repository's). It tells us what
the game was built inside, not how its stages were designed.

| Fact | Where | For us |
|---|---|---|
| Screen 224 x 256, upright, about 59.8 frames a second | `hdl/gpu/gpu_vbeam.v`, `gpu_scandoubler.v` | Our 256 x 224 is the same picture on its side: wider, and shorter up the screen, so an enemy entering at the top reaches the ship sooner than in 1943. A wave copied from it needs slower entries or an edge warning |
| 128 sprites, each 16 x 16 in 16 colors; a big plane or a ship's gun is several | `hdl/gpu/gpu_sprites.v` | Our caps (40 targets, 300 bullets) are well above what one 1943 screen held: its crowding came from few, large things |
| Two scrolling layers of 32 x 32 tiles, each stage one strip a screen wide and 2,048 tiles long; only the upper layer can also shift sideways | `hdl/gpu/gpu_tilemap.v`, `gpu_top.v` | A warship is most likely upper-layer tiles scrolled over the sea, with sprites for its guns: the hull is backdrop, the guns are targets. That is our boss format's split (parts are targets; the body is drawn). Not proof of how its guns fire |
| Some sprites draw under the upper layer | `hdl/gpu/gpu_sprites.v`, `gpu_colormux.v` | Planes passing under cloud or a hull: an effect for Phase G or later, the owner's call |
| A text layer of 8 x 8 characters in 4 colors, always on top | `hdl/gpu/gpu_charmap.v` | The HUD was text cells; its screenshot shows scores along the top, and along the bottom a segmented energy bar and the weapon's name with its seconds left |

Still unsourced after this: the turrets' firing patterns and the wave lists (they are in the ROMs).

### Side-view stages (U.N. Squadron, Carrier Air Wing)

| Idea | From | What it is | Owner |
|---|---|---|---|
| Open sky over a ground line | U.N. Squadron, Carrier Air Wing | Air targets ahead, ground targets below; no walls to hit | Kept (the brief: the side-view models) |
| Ground bosses flown in passes | U.N. Squadron | A long base; the ship comes about and flies it again until every target is down. Three passes is an easy boss | Kept (M5) |
| Planes with one clear role each | U.N. Squadron | Each plane does one thing well | Kept (M4) |
| The biggest weapon belongs to one plane | Carrier Air Wing | The largest homing missile is offered only to the F-14 | Kept (M4) |
| Pilots with a mechanical perk | U.N. Squadron | Shin, Mickey and Greg each change a rule | Kept (M4) |
| Bought ordnance, lost on failure | U.N. Squadron, Carrier Air Wing | Special weapons bought per mission; U.N. Squadron loses everything bought when a mission fails | Kept in a milder form (M2) |
| Money missions | U.N. Squadron | A short optional convoy raid that pays well and repeats | Kept (M2) |
| No grinding for the best ship | U.N. Squadron | Its guide tells players to grind one mission for the $1,000,000 F-200: avoid that; a hull should take one or two systems of saving | Kept as an economy rule |
| In-flight power level | Carrier Air Wing, U.N. Squadron, Darius Twin | Pickups raise the gun for the mission | Dropped: nothing is earned in flight |
| Destroy-everything and no-hit bonuses | Carrier Air Wing | A bonus for every enemy destroyed and one for taking no hits | Kept (M3, M5) |

### U.N. Squadron in detail (arcade 1989, SNES 1991) and Carrier Air Wing (arcade 1990)

What is written, and what is not. "Not confirmed" means nothing in writing was found; do not plan on it.

| Subject | What the sources say |
|---|---|
| Stage types | Each stage is one type: an all-air dogfight, a ground-heavy base, a fortress, a submarine. The first stage mixes tanks, turrets and helicopters from all sides and reviewers called it overwhelming |
| Length | Not confirmed for real play. A tool-assisted run averages 2:20 a mission with its boss at the fastest possible kills |
| Scrolling and terrain | Rightward. Open sky in most stages; narrow passages only late. Scroll speed and any vertical range: not confirmed |
| Ground targets | Tanks, turrets, silo guns, rocket launchers, guns on rails. Their danger is what rises from them: rockets, pillars of flame. Trucks are only unarmed convoys for money |
| Hitting the ground | Bombs and napalm; the A-10's gun fires forward and a second stream 45 degrees down, so it hits the ground from height. Other planes must fly low: "stay low on the deck" |
| Air enemies | Helicopters; fighters that swarm the line of fire; kamikazes; planes from behind; planes launched by a boss. Formation shapes and bullet speeds: not confirmed |
| Fortress bosses | Forest Fortress: "many cannons", taken in an order (front cannons and aircraft launcher, big cannon, rocket launcher, rear cannons), several passes. Ground Carrier: rake the deck low for launchers and rocket ports, then climb for the top edge of the big launcher, the last part. Battleship Minks: front guns optional, big guns by bomb, then the smokestacks |
| Passes | At the end of a boss area the player wraps round and flies it again from the left: repeated passes one way, not a scroll back |
| A flaw | The cave boss's weak point can only be hit by upward weapons two planes carry: a reviewer calls it a serious design flaw. Never make a part only one form can reach |
| The player | A hit starts a "danger" window; a second hit in it kills; it clears in two to three seconds. Gun levels, money, fuel and specials are all earned or bought: none of that is ours |
| Roles | Arcade: F-20 fast forward fire, F-14 air, A-10 forward plus 45 degrees down. Carrier Air Wing: F-14 air, A-6 ground, F/A-18 mixed, chosen before takeoff |
| Praise | Bosses are the highlight: large and readable. Variety of stage types |
| Criticism | Slowdown and unreadable crowds; a late difficulty spike; grinding convoys |
| Carrier Air Wing | A fuel bar that drains with time and hits; scenery that can be shot down onto enemies; tanks that release mines when destroyed; bosses too big for one screen. No ground fortress confirmed |

**What Phase G takes** (named on the stage's plan page): a stage in typed stretches; altitude as the choice over
ground targets; a form that hits the ground from height (the A-10's stream); a fortress stripped part by part
with optional parts and a launcher that sends planes; several passes. **What it leaves:** everything earned in
flight, the danger window (our shields already give a spell of safety), terrain.

### Bosses (Darius Twin, Strikers 1945 II, R-Type III, Radiant Silvergun, Truxton, Thunder Force IV)

| Idea | From | What it is | Owner |
|---|---|---|---|
| Ground fortresses, not beached warships | Truxton, Thunder Force IV | Side-view bosses built into the ground: citadel (stepped walls, towers), foundry (bunkers, smokestacks), nest (hangar mounds in a hillside) | Kept (M5) |
| Destruction that shows | - | Each target leaves a wreck; towers topple, walls slump into dust | Kept (M5) |
| Ship elevators | - | A lift raises a plane out of a pit and it takes off; the elevator is the target | Kept (M5) |
| A weak point that opens | Darius Twin | Destroy a guard part and a hatch opens for a few seconds | Kept (M5) |
| Guns stop while a part is loose | Darius Twin | A broken-off part drifts at the ship; nearby guns hold fire until it dies | Kept (M5) |
| Hidden bonus by kill order | Strikers 1945 | Gold appears only if the guns go before the control tower | Kept (M5) |
| Frantic survivor | Darius Twin | The boss turns frantic if both parts are destroyed | Dropped (M5) |
| Second form | Strikers 1945, R-Type III | Armor first, then a changed form inside | Kept from the second galaxy on (M5) |
| Readable turret programs | kavros 1942, R-Type III | Guns fire fixed steps on a cycle (an aimed pair, a 3-way fan, a ring), rippling along a group; harder means more steps, never randomness | Kept (M5) |
| Twin bosses | Darius Twin | Two bosses take turns; kill the wrong one first and the other gets harder | Dropped (M5) |
| Ordered locks | R-Type III | Blocks that must fall in a set order | Dropped (M5) |
| Boss destruction percent, boss escapes | Radiant Silvergun | Points per percent destroyed, nothing if it escapes | Changed (M5): bosses never escape; a PASSES bonus |

### Rewards (Radiant Silvergun, DoDonPachi, Strikers 1945, Carrier Air Wing, Thunder Force IV)

| Idea | From | What it is | Owner |
|---|---|---|---|
| Color chains | Radiant Silvergun | Kills of one color in a row build a chain | Kept (M5), points only |
| Weapon challenges | Radiant Silvergun | A goal per weapon | Kept, changed (M5): one kill count per gun |
| Earn the bomb in flight | Radiant Silvergun, DoDonPachi | Absorbing shots or combos charge a free bomb | Dropped (M5): nothing is earned in flight |
| Grazing | Radiant Silvergun | Bullets that scrape past add points | Dropped (M5): rewards risk while shields are low |
| Timed pickups | Strikers 1945 | A pickup is worth more at the right moment of its flash | Dropped (M5) |
| Hidden secrets | Carrier Air Wing, Thunder Force IV, Radiant Silvergun | Bonus items hidden in scenery | Dropped (M5): not wanted |
| Collisions cost power, not a hit | Strikers 1945 | Touching a plane knocks the gun down a level | Dropped (M5) |
| Reward for keeping defenses | Thunder Force IV | Reach a mid-boss with the shield up and it drops a bonus | Not interviewed |

### Ship, guns and defenses (Gradius III, Thunder Force IV, Axelay, R-Type III, Darius Twin, Gley Lancer, Arrow Flash)

| Idea | From | What it is | Owner |
|---|---|---|---|
| Guns by game | Thunder Force IV (Thunder Sword, Snake grenades, Free Way), R-Type III (hyper beam), Axelay (orbiting Morning Star), Radiant Silvergun (spread field, lightning lock), Gradius (rear vulcan), Darius Twin (diagonal bombs) | The browser game's 27-gun ladder took these; they are listed for Phase E's second-gun proposals | Kept (M4) |
| Barriers in kinds and grades | Gradius III, Darius Twin, Carrier Air Wing, Thunder Force IV | A front shield, a rotating shield, a force field; three grades that look more worn with each hit | Kept (M2): barrier modules |
| Options and escorts | Gradius III, Thunder Force IV (CLAW), Gley Lancer, R-Type III (Force) | Followers that trail, hold formation, rotate or aim on their own | Kept (M2): option trail, orbit option |
| Wingmen that can be shot off | 1942 | Side fighters fire with the ship and each is lost to one hit | Kept (M2): side fighters |
| Signature moves | 1942 (the loop) | A dodge move per hull | Dropped (M4): hulls differ by guns and specials |
| Special as stock or charge | Arrow Flash | The special is a charge meter instead of a number of uses | Not interviewed |
| Adjustable speed | Thunder Force IV, Gley Lancer | Ship speed set in flight | Not interviewed |
| Enemy fire that swaps your weapon | Axelay | A beam that does no damage but changes the weapon; for us, a beam that forces a form change instead of locking one | Not interviewed |

### Stage structure (Thunder Force IV, Axelay, Radiant Silvergun, Darius Twin, R-Type III, Zanac, Super Aleste)

| Idea | From | What it is | Owner |
|---|---|---|---|
| Branching paths | Thunder Force IV, Axelay, Radiant Silvergun, Darius Twin | A fork to an easy and a hard route with different rewards | Not interviewed |
| Hazards | R-Type III, Darius Twin, Strikers 1945 | Crushing ceilings, rotating walls, lava in a maze, a dam that breaks with the guns on it | Not interviewed; the brief rejected R-Type's terrain as a model |
| Checkpoints | R-Type III | A lost ship restarts at the area, not the stage | Not interviewed |
| Risk contracts | Zanac | Optional modifiers for bonus pay | Not interviewed |
| Harder second loop | R-Type III | Every stage again, tougher and recolored | Not interviewed |
| Score attack | Super Aleste, Strikers 1945 | A few stages in a row for a score | Not interviewed |

## What the browser game's bot measured

Kept for scale only; the restart tunes from its own bot and the owner's play.

- A top-down leg ran 80 to 125 seconds; traffic added about 30 percent to hits taken late in the campaign;
  bullets on screen averaged 0.5 early to 3 late, peaking at 18.
- A three-screen fortress took about 28 seconds a pass at 1 pixel a frame; a good player needed about 3 passes
  in the first galaxy.
- Economy target: new things to buy cost 70 to 80 percent of what a galaxy pays; a hull about 30 percent.
