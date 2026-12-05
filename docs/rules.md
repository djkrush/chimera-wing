# Standing design rules

One line each. A rule comes from the owner (date, and the source in `docs/decisions.md`) or from the design.
Add a rule when the owner states one; never drop one without him.

## The game

- The player liberates the galaxy system by system, planet by planet; a planet is two missions, one in space and one on
  the planet. (owner, 2026-12-05; was four)
- Every mission ends in a boss fight, and the player does not land on the carrier until the boss is beaten. A
  mission is 4 to 5 minutes; ORBIT PATROL, Earth's first, stays near 3 by his word. (owner, 2026-12-05)
- The briefing before a mission tells the kinds of enemies in it and about its boss. (owner, 2026-12-05)
- Every takeoff is with full shields and weapons. Every landing saves. (design)
- A failed mission restarts at that mission's briefing on the carrier. (design)
- The game ends when the player controls every planet in every system that exists in the build. (brief, decision 20)
- A mission may be in any of the four modes; ring and behind-the-ship missions end in a boss too. (owner,
  2026-12-05; the design had them without one)
- No Galaga-style formation stages. (brief, decision 5)
- No on-foot stages, first-person exploring, generational RPG, squadron management or pilots' lounge. (brief)

## The ship

- Three forms, switchable at any time in every mode: Fighter, Guardian, Battloid. (brief, decision 6)
- Each form has a role per mode; every form has at least one job in every mode. (brief, decision 13)
- Fighter: strong, forward only. Guardian: spreads and attacks the ground, much weaker per attack. Battloid:
  very strong, only as direct focused fire on bosses. (design section 6)
- **Nothing is earned in flight:** no weapon levels or upgrades from pickups or kills. (owner, browser game M4;
  playtest note 23)
- **An item may give back what was lost, never more:** the red squadron, destroyed whole, drops one that
  restores a single shield, up to the number the flight started with. (owner, 2026-12-04)
- Every gun can be fired by holding the button down. (brief)
- Every Guardian gun is a spread: the nose fires straight and each arm fires on a diagonal; the angle is the gun's.
  (owner, 2026-12-04)
- No form has armor: a hit costs a shield in every form. (owner, 2026-12-05; the Battloid's mending plate of
  2026-12-04 is removed)
- A gun that charges does nothing until fire is pressed; the press starts the charge and the shot follows by
  itself when it is full, and holding fire fires as fast as it charges (the charge laser: every half second).
  (owner, 2026-12-05, his second word on it the same day)
- A boss's part that takes a hit flashes and has its own sound. (owner, 2026-12-05)
- A boss has no health bar, and the HUD does not name the gun at a change of form. (owner, 2026-12-05)
- Coming about over a boss's hull, the ship stays where it is on the screen; every form does a backflip with a
  half twist. (owner, 2026-12-05)
- Only the Battloid holds the gun pod in its hand; the Fighter and the Guardian carry it under the body.
  (owner, 2026-12-05; Claude's reading of "remove the gun from the guardian form", on a page for him)
- One special, a bomb, two uses a mission: it clears enemy bullets, hurts everything on screen and keeps the ship
  safe for 45 ticks. (owner, 2026-12-04)
- A top-down stage has no ground targets: nothing there that a form cannot shoot. (owner, 2026-12-04)
- A hit that does not destroy an enemy shows and sounds. (owner, 2026-12-04)
- A change of form is animated. (owner, 2026-12-04)
- The game is playable with a D-pad, A, B, L, R and Start; R takes the next form and L the one before. (owner,
  2026-12-05; the design had Select change form)

## Enemies and bosses

- Every enemy is a machine: no animals, fish or bugs. (owner's art direction)
- A boss is built whole with its mission; no small stand-in boss is built first. (owner, 2026-12-05)
- Side-view bosses are ground fortresses, never ships. Capital ships are the top-down bosses. (owner, M5)
- Bosses never escape. (owner, M5 interview)
- A capital ship is flown over, not fought at a standstill: the ship flies its length fighting its guns, and comes
  back over it from the other end as many times as it takes to destroy it. (owner, 2026-12-04)
- Boss guns fire by fixed programs that can be learned, never random cooldowns. (owner, M5 interview)
- Stages are open sky: no terrain collisions or memorized routes. U.N. Squadron and Carrier Air Wing are the
  side-view models, not R-Type. (brief)

## Story and science

- The science is real epigenetics. The villain may be evil; her science must be right. Check every fact; invent
  no biology. (owner, browser game)
- The story keeps Voss and Mira, widened with new characters and fresh research. (brief, decision 11)
- A radio message that stops play costs the player a pause: keep them few. (owner, browser game M4)

## Look and sound

- 256 x 224, square pixels, 15-bit color, 5-step ramps, no soft edges or gradients. (design)
- Effects are made in Blender, whatever the art route. (design section 13)
- Music is Acen-derived: 1992 breakbeat hardcore tempo and harmony, original melodies. (brief, decision 12)
- Nothing a player sees or hears goes in without the owner's choice on a page. (design)

## Money

- Every paid art take states its cost and the balance first; RD Lite before RD Core or RD Pro. (design)
- Balance on story income alone; repeatable missions are marked in the journal and the report. (brief)
