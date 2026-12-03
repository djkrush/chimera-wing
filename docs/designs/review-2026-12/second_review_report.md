# Second review of the revised design

Target: `docs/designs/chimera-wing-godot-foundations.md` as revised on 2026-12-03 (779 lines). Three reviewers,
each in a fresh context: a design critic on lines 1 to 515, a build-readiness reviewer and a file checker on
lines 516 to the end. Nothing was run.

## Verdict

**The architecture now holds. Phase A can be built with small fixes. Phases B to G are not yet specified well
enough to build from, and three of them describe the browser game incorrectly.**

- No blocker in the architecture. All but three of the first review's architecture items are resolved; the
  three are partly resolved (the bot's seeds, how the budget is measured, two undefined terms).
- Every blocker from the first review's build-plan stage is resolved or partly resolved.
- New blockers: 7, all in Phases B to G.

## Facts about the browser game the design gets wrong

Found by the file checker against the code. These matter most, because two of them fed questions the owner
answered.

| Design says | The code says |
|---|---|
| The CHIMERA's guns are twin cannon or vulcan (Fighter), spread shot or wave (Guardian), bomb or homing missile (Battloid) | The CHIMERA has one gun per form and no upgrades: twin (Fighter), spread (Guardian), laser (Battloid). Vulcan and wave are another hull's upgrades. Bomb is a Guardian gun. Homing is a late gun from the top of the ladder. (`js/pilots.js:29-30`, `js/weapons.js`) |
| The special is a bomb that clears bullets and damages everything, three uses | That weapon exists as MEGA CRUSH and belongs to other hulls. The CHIMERA starts with CLUSTER and can buy GENE SHIELD. Uses come from the pilot's stat, 1 or 2. (`js/specials.js`) |
| Starting numbers are "taken from the gun tables" | The gun table holds only a cooldown and a cap per gun. Damage, speed and offsets are in the firing code. Form speeds are 2.4, 1.8 and 1.3 with one hit-box number each, in a 424-wide field. |
| Song data is "tempo, echo, sections, parts" as JSON | The browser game builds each song part with a JavaScript function. Only the flattened result (tracks of notes) can be stored as data. |
| The sound tool follows the browser game's model: notes, attack and decay, eight voices, one echo | A voice there also slides, bends, has vibrato and swell; nearly every sound effect uses a slide. There is no eight-voice limit (one song has ten tracks). The output passes through a filter and a compressor. Samples pass through an encoder. Several instruments use random numbers. The reference renderer in The Last Shogunate plays at constant pitch and uses a different echo and different drum letters. |
| Every song loops from its start | True of four songs; three are played once. |
| The sound effects list (a shot per gun, special, pause, clear, fail) | The browser game has 26 effects under other names. Guns share three shot sounds. "Clear" and "fail" are short songs, not effects. |
| The font is exported with the sprites | The font is a private bit table, not a picture. It has to be drawn out character by character. |
| Earth's enemy is `mig` | The type is `fighter`. Earth uses seven types: fighter, bomber, methyl, gunship, sniper, heavy, sam. |
| The CHIMERA has side-view banking frames | It has none; side pitch is a rotation done as the game runs. |

## New blockers

| # | Phase | Finding |
|---|---|---|
| N1 | B | Song data cannot be the browser game's structure; a format has to be designed. |
| N2 | B | The sound tool's description omits most of what a voice does. |
| N3 | C, F | The font cannot be exported as described, and it would arrive as a placeholder, which fails sign-off. |
| N4 | D to G | Nothing maps an id in a data file (an enemy, a song, a backdrop) to a picture or sound file, so the registry check and the drawing code cannot work. |
| N5 | D | The event-line example (`spawn mig 280 200`) contradicts the event table, which has no `spawn` and no positions. |
| N6 | D | Phase D's ship needs hull, gun and role data that Phase E creates. |
| N7 | E, F | Stage data fixes one gun per form and nothing switches to the other three, yet the sign-off requires all six. |

## Majors, grouped

**Architecture (design critic)**

- The checked event list is too coarse: with only hits, kills, form changes and a summary every 900 ticks, a
  change to a speed or a path that moves no kill would pass the replay test. Add `spawn`, and a short state
  line every 60 ticks (random state, ship position, live counts).
- The input record has a `start` bit although pause is outside the simulation, and the form-jump keys change
  play without being recorded.
- "Same build" is the wrong promise: recordings are replayed by every later commit. Say "the same Godot
  program on this PC", and make an engine upgrade a commit of its own that only re-makes recordings.
- A stage can become unwinnable: a boss part's `needs` list is unchecked (the example names a part that is
  not there); a full target pool could refuse a boss part; a ground boss can be hit only by ground-capable
  bullets, which only the Guardian has in side-view, so the Battloid could not hurt it.
- The bot pass marks (16 of 20 clear, 15 of 20 fail) measure the bot more than the stage, and 40 long runs
  per stage cannot fit a 10-minute deadline. Gate only on the extremes and report the rest.
- The budget test does not say what the 300 bullets are, which program runs it, or whether a skipped test
  counts for sign-off.
- Side-view ground is one number: nothing says what happens to the ship or a bullet at ground level.
- The sign-off list asks for things that do not exist by Phase F: "defeat" returns to a briefing that is not
  built; the font is a placeholder.
- One shared bullet cap lets enemy fire block the player's shots. Use separate caps.

**Build plan (readiness reviewer)**

- Gun and bullet formats cover only a straight shot. Spread, wave, blast and homing need fields; "armored"
  has no rule.
- Enemy path curves, the bullet kinds `drop`, `split` and `seek`, and the boss fire steps `fan3` and
  `ring_slow` are named but not defined.
- No format for the sound effect and song files.
- The stage format has no target length for the bot test to read; the 20 seeds are not named.
- Python: no test runner or packages named.
- The build stamp reads a file created three phases later; Phase D's first-look build has no way to start
  its stage; `play/build/` is not ignored, so journals written there would be tracked.
- Phase C: a session cannot paste a script into a browser console; the Retro Diffusion endpoint and key
  name are not given; the converter's "main colors" rule is still undefined.
- Whether the owner approves a stage's plan before it is built is unclear.

**Repository (file checker)**

- The merge is a fast-forward and meets no obstacle. Both pushes do real work.
- No row commits `docs/` on `develop`.

## Assessment

Two reviews have now found the same pattern. The parts of the plan written from knowledge of the real files
(Phase A, the architecture) hold up. The parts written without reading the code they depend on (sound, the
art export, the ship's numbers) do not, and each review finds another layer.

Specifying Phases B to G file by file in this document, before the phase before each has been built, repeats
that fault. The owner already chose one phase at a time for the modes. The same rule fits every phase:

- **This document keeps** the architecture, the rules, each phase's goal and exit check, and Phase A file by
  file.
- **Each later phase begins with a short phase plan,** written by the session that will build it, after it has
  read the browser-game files that phase draws on. The file tables for Phases B to G in this document become
  starting notes for those plans, not instructions.
- **The corrections above are applied now** to the architecture and to the facts, so no later session starts
  from a wrong statement.

## For the owner

1. **The six guns.** The interview offered guns the CHIMERA does not have. A choice is needed: which two guns
   per form the starting ship carries.
2. **The special.** The bomb chosen in the interview exists in the browser game as MEGA CRUSH, on other
   hulls. Keeping it for the CHIMERA is a new choice, not a carry-over. Uses were 1 or 2 by pilot stat there;
   the design says 3.
