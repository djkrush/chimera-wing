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

## Not yet researched

| Game | Needed for | When |
|---|---|---|
| 1943 | Top-down mode, the battleship boss | Before Phase F's plan |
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
