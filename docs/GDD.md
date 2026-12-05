# Chimera Wing: the game

What the game is. The design (`docs/designs/chimera-wing-godot-foundations.md`) is the authority; this file
grows as phases are approved. Anything marked *open* is the owner's to decide and has a row in
`docs/roadmap.md`.

## The idea

A transforming fighter, the CHIMERA, flies off a space carrier to free the galaxy from Dr. Helena Voss, a rogue
epigeneticist who controls the galaxy's pilots by switching their genes on and off. The player liberates the
galaxy system by system and planet by planet. The game ends when the player controls every planet in every
system that exists in the build, so after every approved system there is a finished game of a known size.

## A planet: two missions (the owner, 2026-12-05)

His words: "Each mission should end in a boss fight. Each planet then only needs two missions to conquer it. One
should always be in space and the other on the planet. This should work for top-down like 1943 and this should
work in side-view like UN Squadron. The player does not land back on the carrier until the boss is defeated. This
means each mission should be longer (4-5 mins) but there will be less of them so the overall game time will
decrease. The pre-mission briefing should detail the types of enemies the player is up against and also
information about the boss."

| Mission | Where | Ends in | Mode | Target length |
|---|---|---|---|---|
| 1 | In space | The space boss | Any of the four | 4 to 5 minutes |
| 2 | On the planet | The planet's boss | Any of the four | 4 to 5 minutes |

Ring and behind-the-ship missions get bosses too (the owner, 2026-12-05). The phases re-planned for this shape
are with him on a page (`docs/roadmap.md`, Now). The table below is the plan this replaces, kept until he answers.

### The plan before 2026-12-05: four missions

Each mission has its own briefing, hangar loadout, carrier takeoff and carrier landing.

| Mission | Objective | Kind | Mode | Target length |
|---|---|---|---|---|
| 1 | Destroy the enemy fighters in space | Action, no boss | Ring or behind-the-ship | 2 to 3 minutes |
| 2 | Fight through to the space boss and defeat it | Boss | Top-down or side-view | 4 to 5 minutes |
| 3 | Destroy the defending forces in the atmosphere | Action, no boss | Ring or behind-the-ship | 2 to 3 minutes |
| 4 | Fight through to the enemy base and defeat it | Boss | Top-down or side-view | 4 to 5 minutes |

- Every takeoff is with full shields and weapons. Every landing saves the game.
- A failed mission restarts at that mission's briefing on the carrier.
- A taken planet offers repeatable missions (patrol, repel a counter-attack) for earning money. The mode is
  picked at random on each visit, sometimes with a boss.
- Earth's bosses: a battleship in orbit (mission 2) and the HISTONE BUNKER, a ground fortress (mission 4).

## The four modes

| Mode | Model | The ship | Status |
|---|---|---|---|
| Top-down | 1942, 1943 | Moves across and forward; enemies come from ahead | Phase F |
| Side-view | U.N. Squadron, Carrier Air Wing | Moves forward and up over a ground line; open sky, no terrain to hit | Phase G |
| Ring | Gyruss | Flies a circle and fires toward the center of the screen | Phase H |
| Behind-the-ship | Afterburner | Seen from behind, enemies at depth | Phase H |

## The ship

The CHIMERA has three forms, changed at any time: R takes the next (Fighter, Guardian, Battloid, then Fighter
again) and L the one before.

| Form | Top-down | Side-view |
|---|---|---|
| Fighter | Fast, small target, strong forward-only gun: for dodging and single targets ahead | Fast, strong forward-only gun: for air targets and getting past heavy fire |
| Guardian | A wide spread, much weaker per hit: for clearing groups | Fires forward and down at the ground, much weaker per hit: for turrets, tanks and base parts |
| Battloid | Slow, very strong focused fire: for boss parts | Slow, very strong focused fire: for boss parts |

- **Guns.** Two per form, all owned from the start (the owner, Phase E): twin cannon and vulcan (Fighter), 3-way
  spread and helix wave (Guardian), charge laser and shotgun (Battloid).
- **Special.** One, a bomb, two uses a mission, refilled at takeoff: it clears enemy bullets on screen, hurts
  every target in view and keeps the ship safe for 45 ticks.
- **Shields.** A hit costs one shield in every form (no form has armor) and gives a short spell of
  invulnerability; a hit at zero shields fails the mission.
- **Controls.** D-pad moves; B fires (held down fires continuously); A uses the special; R and L change form;
  Start pauses; Select does nothing.
- Nothing is earned in flight: no weapon levels or upgrades from pickups.

## Silencing (*open*, Phase L)

In the browser game an enemy beam locked out the form the ship was in until a TET capsule restored it. It is to
be redesigned after the Planet 1 milestone, once the new ship has been flown. What the redesign must satisfy is
in the brief (`docs/designs/chimera-wing-godot-restart.md`, B6): seen coming in every mode, a way to restore a
form in every mode, never left with no usable form, every form still worth having.

## Story outline

Carried from the browser game (`legacy/README.md`, `legacy/js/story.js`); to be widened with new characters and
fresh research when briefings are built (Phase J). The text below is the starting point, not approved script.

- **Dr. Helena Voss** never changed a letter of anyone's DNA. She changed which genes are *used*, and so took
  over the galaxy's pilots.
- **Dr. Mira Kato** was her lab partner. She built the CHIMERA to stop her, and briefs the pilot before each
  mission on a real piece of epigenetics (Waddington's landscape, the Dutch Hunger Winter, agouti mice, queen
  bees, X-inactivation, imprinting, Yamanaka's reprogramming), why the planet matters and what its boss is. Voss
  answers.
- Voss's own story is told in order as systems are secured, whichever route is flown.
- The enemies carry the theme: methylators silence, acetylated (gold) machines are faster and fire more, TET
  enzymes restore. Boss names come from the machinery of the epigenome (HISTONE BUNKER, DNMT1 COPIER, HDAC
  FORTRESS, CTCF BARRIER).
- The browser game ended at Voss's Citadel in Andromeda, a base with double-helix towers, and then looped as
  the Echo campaign. Where the restart ends is set by how many systems are built.

## The first milestone: Planet 1

Earth's four missions played by the owner, with briefing and the Voss and Mira story, the hangar (two guns per
form), carrier takeoff and landing with save, and a title screen with pilot choice. Not in it: the shop, the
star map, repeatable missions, silencing and TET capsules, more than one special, more hulls and guns, Hard
mode.

## After the milestone

One planet at a time, then one system at a time, each approved; hulls and guns grow per system; the economy
follows a rule per system (*open*: things to buy worth 70 to 80 percent of that system's pay). The game is
ready for another player when the owner has played it from start to finish on Normal and judges its length and
difficulty about right.
