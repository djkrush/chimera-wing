# Playtest notes, September and October 2026

The owner's ideas from his last playtest of the browser game, which did not reach the end of the campaign. He
gave this list on 2026-12-02 at the start of the restart brainstorm. The notes are in his words, unedited.

The list was written before milestones M1 to M5 of the browser game shipped, so some notes describe things
that were later changed there. Phase A of
[the design](./chimera-wing-godot-foundations.md) gives every note a place in `docs/roadmap.md`.

## The notes

1. Add hangar where you choose ship and weapon loadout for mission. Each ship may excel at different mission
   types.
2. Add ship upgrade for "life support" that is required to do missions in certain biomes
3. Fix side scrolling boss so it doesn't look like a beached battleship
4. Add many more mission types. Galaxian circle play, first person base explore mode, trench run.
5. Add upgrades to space carrier that allow better engines needed to travel to other star systems
6. Add overhead "commando" style mission type where the pilot and his hand gun fight off bosses or rescue
   hostages. "Fly in, land, rescue"
7. Add side scrolling pilot missions where the pilot is out of the ship and plays like Rolling Thunder or
   Shinobi.
8. Add store items and skills for missions where pilot is out of ship. Like Body Atmor, Better hand guns,
   grenades, machine guns
9. Explore other ways or battle modes that involve the Space Carrier
10. Pilot attributes/skills should be more verbose and have more options like dnd
11. Star backgrounds should contain constellations like Orion and Big Dipper
12. Final boss should look a DNA double helix super battleship.
13. Space battle to enter then Sky battle, then Land batyle, then exit ship for base explore and hostage
    rescue/assassination/etc
14. Generational RPG. The decisions the main character makes affect the traits of the kid
15. Space station pilots lounge lets you mingle with other pilots. Buy them drinks. Speak to bartender and
    other patrons to learn gossip, hints and tricks about game, and build relationship points that lead to
    making children.
16. Squadron mode where you hire pilots to choose when doing a mission. A lilot is fatigued after a mission
    which forces user to choose another squadron pilot for next mission. All squadron pilots level up like
    main pilot. Buying from market can affect any pilot in squadron. When choosing a pilot for a mission you
    also need to decide what the other squad members do during the mission. Example: Socialize, Workout,
    Train, Rest. Each decision has a probability to have a positive or negative effect that affects the
    Epigenetics of the character.
17. Load pictures from lounge as possible graphics update to bosses or stations.
18. The sun graphic on the star base screens need improvement. It should spin like the planet.
19. When a mission is over and the ship is landing the game should hide all visible weapon and special shots
    and effects
20. Space Carrier should be able to send out probes to find new planets, systems, galaxies and also learn
    more about mission and gain advantage
21. Enemy boss aircraft carriers need to be as big or bigger than our space carrier. Also graphics on space
    carrier are way better quality than boss graphics
22. Main menu should have a jukebox where the user can play any song
23. The game is too easy. The ship weapons were all maxed when I left the first stage. Maybe getting hit
    causes damage to the ship and a weapon loses some power as a result. Player has to re-level it. Maybe
    weapon upgrades must be purchased or come only with buying new ships.
24. Check browser memory usage of current game and as new features are added.
25. Remove Galaga style stages for Galaxian style stages and flip planet so it is on top instead of bottom.
26. In 1942, some enemies stay on screen longer and take more hits to kill. While they are on the screen
    they keep shooting which makes them a prority fir focused fire or special weapon.

## What the owner has already decided about them

From the brainstorm and the interviews of 2026-12-02 and 2026-12-03. Notes not listed here are undecided.

| Notes | Decision |
|---|---|
| 6, 7, 8 (commando and on-foot pilot missions and their shop items) | Dropped. |
| 4 (first-person base exploring only), 13 (the "exit ship" part only) | Dropped. |
| 14, 15, 16 (generational RPG, pilots' lounge, squadron mode) | Dropped. Note 17 depends on the lounge. |
| 4 and 25 ("Galaxian circle play") | Kept, as a ring mode in the style of Gyruss: the ship flies a circle and fires toward the center of the screen. The Galaga-style stages are removed. |
| 13 (space battle, then sky battle, then land battle) | Kept, as the four missions per planet: fighters in space, the space boss, the defending forces in the atmosphere, the base. |
| 1 (hangar) | Kept. In the Planet 1 milestone with two guns per form. "Each ship may excel at different mission types" waits for more hulls. |
| 23 (too easy; weapon upgrades must be purchased) | The restart has no weapon levels earned in flight. Difficulty is set by playtesting from the first mode. |
| 3, 12 (beached battleship; double-helix final boss) | Both were answered in the browser game's M5 (ground fortresses; a helix finale). Side-view bosses stay ground fortresses in the restart. |
| 26 (enemies that linger and keep shooting) | Answered in the browser game's M3. To be carried into the top-down mode's design from the research notes. |
| 19 (hide shots when landing) | To be built into the carrier landing. |
| 2, 5, 9, 10, 11, 18, 20, 21, 22, 24 | Candidates for after the Planet 1 milestone. Note 24 becomes a memory check on the Godot build. |
