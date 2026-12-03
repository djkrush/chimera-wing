# Chimera Wing: restart in Godot, modes proven before missions

* **Author:** Matt Brock
* **Date:** 2026-12-02

This brief replaces the earlier one of the same day, which planned a faithful port. The owner chose a restart
after the first review.

> **Superseded in part (2026-12-02).** The design document [chimera-wing-godot-foundations.md](./chimera-wing-godot-foundations.md) changes four points of this brief: the screen is 256 x 224, not 424x240; a planet has one campaign mission in four parts with two bosses, not three story missions and one boss; the ring and behind-the-ship stages are approach parts with no boss; and there are no throwaway tests. Where the two differ, the design document holds.

## Overview

Chimera Wing today is a shooter in plain browser JavaScript: about 12,150 lines under `js/`, one global `Game`
object, no tests, and no image or audio files. It was built from one prompt and a few follow-ups, and nobody
has played its campaign to the end. The owner has since finished The Last Shogunate in Godot 4.7 with a
stricter process and wants Chimera Wing made the same way.

The plan:

1. **Restart, not port.** A new Godot 4.7 game. The JavaScript game is kept as a reference and as a source of
   placeholder art.
2. **Windows only** until a release candidate. Android phones and tablets come after that.
3. **Process copied from The Last Shogunate.**
   - The new `CLAUDE.md` opens with that project's first tenet: Claude is responsible for development,
     maintenance and upkeep; engineering calls are Claude's; creative, style, spending and sign-off calls are
     the owner's.
   - Tests, a saved bot, a play journal and a playtest-report skill.
   - Approval pages: the owner sees art takes, songs, balance changes and mode designs before they go in, so
     that a playtest is not stopped by a song, graphic or backdrop he dislikes.
   - Branches `develop` and `main`. Claude pushes `develop` when all tests pass. `main` moves on the owner's word.
4. **Phase 1: a proving ground.** Every capability is built as a stand-alone test stage and signed off before
   any mission exists. A mode that is not approved stays out of the game.
   - Menus: HUD, mission briefing, shop, hangar.
   - Play modes: a 1942-style top-down stage, a U.N. Squadron-style side stage, a Gyruss-style ring stage (the
     ship flies a circle and fires toward the center), an Afterburner-style behind-the-ship stage.
   - Boss runs: the U.N. Squadron-style ground base and the 1943-style battleship, which may now be fought in
     space as well as in an atmosphere.
   - Also required: the carrier takeoff and landing, and the star map with spinning planets.
   - The ship keeps its three forms (Fighter, Guardian, Battloid) in every mode.
   - The Galaga-style formation stages are removed. The form-silencing mechanic is redesigned.
5. **Phase 2: content.** One planet at a time, then one system at a time, each approved before the next.
   - A planet has three story missions leading to one boss, plus one repeatable mission in a random mode for
     earning money.
   - Hulls and guns start as a small set and grow system by system.
   - The epigenetics theme and the Voss and Mira story are kept, widened with new characters and fresh research.
   - The game grows until playtesting says the playing time is right.
6. **Art and music.** Blender first. Retro Diffusion for major pieces; Claude asks for money when it will make
   a difference. The SNES-style look stays (424x240, 15-bit color, Mode 7 planets, banded skies). Music stays
   Acen-derived, made by a new skill and chosen on a page.

Success, in the owner's words: he playtests until he judges the game ready for another player, so that player
does not spend their time on faults he would have found himself.

## Analysis

Seven independent reviewers read both projects a second time, with no knowledge of this conversation. The
restart answers the first review's largest objections: nothing has to match the old game, every planet is a
checkpoint, and the Android unknowns are deferred. The second review found 7 blocking problems and 14 major
ones. No reviewer ran anything; statements about Godot speed and effort are inference.

### Blocking problems

**B1. Four camera views need one shared play space, or everything is written four times.**

- The current game's only abstraction is `orient(x, y)`, a 90-degree turn. Even between its two flat views it
  leaks: 46 separate top-down-or-side branches across 10 files, including in guns, beams and enemy aim.
- Requirement: the game simulates once in three axes (sideways, up and down, forward). Guns, bullets, enemies,
  hits and aiming exist only there. Each mode is a different way of drawing and steering that space:
  - top-down and side use sideways plus forward;
  - the ring wraps sideways into an angle, with forward pointing inward;
  - behind-the-ship uses sideways plus up and down, with forward as depth.
- Each gun states how it behaves in each view, or is excluded from a mode.
- If the top-down and side modes are finished first, the shared space will be shaped for flat views and the
  other two will not fit. A throwaway test of the ring and behind-the-ship views must come before the shared
  interface is fixed.
- A bullet pattern that reads clearly in one view may be unfair in another. Each gun and enemy pattern needs a
  check per view.

**B2. The bot is new work.**

- The Last Shogunate's bot replays a solved route through game state and presses no buttons. A shooter has no
  such route.
- Rules to fix before the first commit:
  - all play logic steps on a fixed 60-per-second tick;
  - one seeded random source per stage;
  - input is read from a per-tick record that can be saved and replayed;
  - collisions are done in the game's own code;
  - the same seed and recording must give the same journal, with no window open.
- Two bots: a replay of recorded input, for catching regressions, and a dodge-and-shoot player run over about
  20 seeds.
- A bot can judge whether a stage can be finished, softlocks, unavoidable hits, pay per minute and crashes. It
  cannot judge feel or readability; that stays with the owner.

**B3. "Signed off or left out" has no criteria.**

- The Last Shogunate ended every step with a playable build, screenshots, a "what to try" list and a written
  "done when, and if it fails" line.
- Proposed contents of every proving-ground stage:
  - all three forms flyable and firing;
  - one enemy for each bullet kind;
  - a version with a boss and one without;
  - HUD, pause, defeat and clear;
  - journal events for each;
  - a bot run that clears it and one that fails it;
  - a frame-time budget.
- Each stage also needs a third outcome, "revise", with a limit on rounds, and a statement of which mission
  kinds disappear if the mode is rejected.

**B4. A mode approved alone can fail once missions use it.**

- Proposal: a sign-off is provisional until the mode's first real mission is approved.
- A "stitch" stage chains two modes with takeoff and landing.
- Planet 1 is an integration gate: every mode's bots run again at the lowest and highest difficulty.

**B5. "Three forms in every mode" is undefined, and the ship itself is not on the build list.**

- Forms are defined today for two views only. Six modes times three forms is 18 combinations, and each hull and
  enemy needs up to two new views drawn.
- The owner's decision: is a form the same thing everywhere (a gun set, a speed and a hitbox), or does each
  form have a role per mode (fire arc, speed, guard)? May a mode be approved with fewer than three forms?
- Three forms in four views is the largest unpriced art cost in the plan.

**B6. The silencing redesign has no constraints yet.**

- A correction: silencing does not live only in the Galaga stages. Side missions and fortress bosses also
  silence forms (`js/side.js`, `js/bosses.js`). Only the capture-beam formation behavior leaves with them.
- What the redesign must satisfy:
  - it is a state of the ship, delivered by something the player can see coming in every view, including at
    depth and toward the ring's center;
  - it needs no formation as its source;
  - every mode has a way to restore a form;
  - the ship is never left with no usable form;
  - every form stays worth having in every mode;
  - its rules sit in plain code a bot can test.
- One reviewer proposed methyl marks that build up on a form and are removed gradually by TET. That costs a
  HUD meter and loses the capture-and-rescue drama, and its biology was not researched. It is an option for the
  approval page, not a recommendation.

**B7. Nothing defines a first finishable game.**

- The current game's fault is that it was never played through. "No target length" keeps that fault.
- The Last Shogunate fixed "Mission 1 complete" as its reference point and later cut 15 planned missions to 11.
- Proposal: the first milestone is "Planet 1 played start to finish by the owner", with a provisional ceiling
  of one system. The game may grow past it, but there is always a finished game of a known size.
- "Release candidate", "ready for another player" and "obvious faults" need a written checklist.

### Major problems

- **Menus before modes is the wrong way round.** A HUD needs a mode under it, a shop needs income numbers, and
  a hangar needs hulls and guns. The Last Shogunate proved its action stage first and built menus later.
- **The base run and the battleship run are not separate views.** They sit on top of the side and top-down
  modes. Phase 1 is four views plus two set pieces, with one hull, one gun per form and about three enemy kinds.
- **The ring and behind-the-ship modes have no existing code to learn from.** Test both early and expect that
  one may be left out.
- **The economy can be designed without a target length only as a rule per unit.** For example: each system
  adds things to buy worth 70 to 80 percent of its story pay, and the gun ladder grows one rung per system.
  This rules out purchases that span the whole campaign, and the last system needs a capstone.
- **The repeatable money mission can hide balance faults.** Balance on story income alone. The playtest report
  flags any planet where repeatable income passes about a quarter of the total, or where a story mission was
  failed and then cleared after grinding. "Random mode" needs defining: random on each visit, or fixed per
  planet.
- **What fits from The Last Shogunate.**
  - As it is: the first tenet, the branch rule, the fast and full test commands, the build stamp, the vault,
    the review-page builder, the Retro Diffusion script, the Blender effect scripts, the suite-health test.
  - With rework: the play journal, the play-time reader, the playtest-report skill.
  - Not at all: the beatability solver, level check, reach audits, quick start, walkthrough replay, and the
    tile and people art tools.
- **The journal needs its own versioned event list:** leg start and end carrying the mode, seed, mission,
  a repeatable flag, passes, shot-down percent, hits, time in each form, time silenced and credits; plus form
  changes and special-weapon use.
- **One kind of target.** Today damage is routed to four different functions by a text label, and homing keeps
  a second list. The new game should have one "take damage" rule for planes, boss parts and ground targets.
- **The art plan needs a route per asset class.** "Blender first" goes further than The Last Shogunate did; it
  used Blender for effects only. Also missing: a spend threshold per request, a rule for replacing
  placeholders, and a step that reduces Blender output to 15-bit color with no soft edges. Exporting the
  current sprites is feasible with a console script; rotated and banked frames are drawn at run time and need
  extra handling.
- **The Acen skill is wholly new.** Neither existing music skill covers that style. It needs an instrument
  set, a voice limit and a loop rule. The reusable part of the old game is the song data as text, not the
  audio, which is synthesized live with random noise.
- **The old tables are reference, not imports.** They are tuned for 168 stages and two-leg strongholds. Story
  text is the most reusable part.
- **Choices that are cheap now and costly on phones later:** keep input to a D-pad, A, B, Select and Start;
  make every gun able to auto-fire; keep the HUD clear of thumb areas; pool bullets under a cap.
- **Missing before the first commit:** project settings at 424x240, an input map, a save format, a data-table
  format, the repository and branch choice, and a tag on the JavaScript game.
- **One boss per planet against three story missions:** is the boss the end of the third mission, or a fourth?

### Where the reviewers disagreed

- **How wide Phase 1 is.** One lens says prove only the two or three modes Planet 1 uses and defer the rest,
  along with the music skill and paid art. Another keeps all six but orders them with early tests. The owner
  has already decided all modes are approved first, so the second view is the one carried forward.
- **When silencing is designed.** Before the first mode sign-off, or after the forms are proven in two modes.
- **The economy's unit.** Per planet or per system.

### The trade-off, and how to remove it

The plan accepts a trade-off: approving every mode before any mission means a long stretch with no game. The
reviewers' resolution is to make the proving ground end in a complete loop, not a set of separate demos:
takeoff, star map, briefing, one mode, landing, shop, hangar, driven once by the bot and once by the owner.
The ideal result is that Phase 1's exit is already a one-mission game, so Phase 2 only adds content.

### Order of Phase 1 the reviewers converged on

0. **Foundations.** The split between simulation and drawing, the seeded tick, the test command, the journal,
   the bot's skeleton, the build stamp, the page builder, the placeholder art export.
1. **The ship.** Three forms, guns, damage. The silencing design goes to an approval page.
2. **Top-down stage,** with the HUD, bot and journal.
3. **Throwaway tests** of the ring and behind-the-ship views, before the shared interface is fixed.
4. **Side stage.**
5. **Battleship run, then base run.**
6. **Ring and behind-the-ship in full,** if their tests passed.
7. **Briefing, takeoff and landing, star map.**
8. **Shop, then hangar,** on stand-in prices.
9. **The exit loop** and the owner's sign-off.

This keeps the owner's order within menus (HUD, briefing, shop, hangar) and within modes (top-down, side, ring,
behind-the-ship), but interleaves them so each menu has something under it.

## Goals vs. Non-Goals

* **In-Scope Goals:**
  * A new Godot 4.7 game for Windows.
  * The Last Shogunate's process: first tenet, tests, bot, journal that marks repeatable missions, playtest
    report, approval pages, `develop` and `main`.
  * Phase 1: every menu, mode and boss run approved or left out before missions are built.
  * The three-form ship in every mode, with a redesigned silencing mechanic.
  * Carrier takeoff and landing; the star map with spinning planets.
  * Phase 2: planets and systems built and approved one at a time; three story missions and one boss per
    planet, plus one repeatable money mission.
  * A small hull and gun set that grows per system.
  * The Voss and Mira story, widened and re-researched.
  * Blender-first art, Retro Diffusion on request, an Acen-derived music skill.
* **Out-of-Scope Non-Goals:**
  * A faithful port, old save formats, and matching the JavaScript game's balance.
  * Galaga-style formation stages.
  * Android, until a release candidate exists. iPhone and web targets.
  * A fixed campaign length.
  * Dropped outright: commando and on-foot pilot stages, first-person exploring, the generational RPG, squadron
    management, the pilots' lounge.
  * Not yet placed: carrier upgrades, probes, the life-support upgrade, the jukebox, the spinning sun,
    constellations, larger boss carriers, Normal and Hard modes, and the M6 list in `FUTURE.md`. They go into
    the new roadmap as candidates.

## Alternatives Weighed

- **Keep the browser game and restructure it in place.** Rejected by author: Godot gives the same toolchain
  and file layout as The Last Shogunate, and exports to Android.
- **A faithful port to Godot, checked against the JavaScript game.** Rejected by author after the first
  review: start over and build one planet at a time, so length is found by playtesting.
- **Windows and Android from the start.** Rejected by author: Windows only until a release candidate.
- **Prove modes inside the first planet.** Rejected by author: the basics must be approved before any mission
  is built, as on The Last Shogunate.
- **Prove only the modes Planet 1 needs.** Raised by one reviewer. Rejected by author in advance: all modes
  are tested and signed off first.
- **A boss at the end of every mission** (as in 1943 and U.N. Squadron). Rejected by author: one boss a planet.
- **R-Type as the side-stage model.** Rejected by author: U.N. Squadron and Carrier Air Wing are preferred.
- **Keep the Galaga-style stages.** Rejected by author: the 1943-style top-down replaces them.
- **Commando and on-foot stages, first-person exploring.** Rejected by author after challenge on cost.
- **Generational RPG, squadron management, pilots' lounge.** Rejected by author.
- **Retro Diffusion for most art.** Rejected by author: cost. Blender first.
- **The Last Shogunate's music styles.** Rejected by author: keep the Acen-derived style.
- **Claude never pushes.** Rejected by author: Claude pushes `develop` on green tests; `main` on his word.

## Key Decisions & Staging for Next Steps

Decided by the owner:

1. Restart in Godot 4.7. Windows only until a release candidate.
2. The first tenet opens the new `CLAUDE.md`, keeping "done means merged".
3. `develop` and `main` as on The Last Shogunate; Claude pushes `develop` when all tests pass.
4. All menus, modes and boss runs are approved on a proving ground before the first planet.
5. Modes: 1942-style top-down, U.N. Squadron-style side, Gyruss-style ring, Afterburner-style behind-the-ship,
   the ground-base run, the battleship run in space or atmosphere. No Galaga-style stages.
6. Three forms in all modes. Silencing is redesigned.
7. Carrier takeoff and landing and the star map are required.
8. A planet is three story missions, one boss, and one repeatable random-mode money mission. The journal and
   the playtest report mark repeatable runs.
9. One planet, then one system at a time, each approved; length is set by playtesting.
10. Hulls and guns start small and grow per system.
11. The story keeps Voss and Mira and the epigenetics theme, with new characters and new research.
12. Current art may be used as placeholders. Blender first; Claude asks for Retro Diffusion money when it will
    make a difference. Acen-derived music from a skill.
13. **Forms have a role per mode.** The player can switch between all three forms in every mode. A form may
    behave differently from mode to mode and be stronger in some than others (for example, the Guardian fires
    at the ground in a side stage but not in a top-down or ring stage; the Fighter may suit space best).
14. **The build order is Claude's to set.** The owner's menu and mode orders were suggestions. The interleaved
    Phase 1 order in the Analysis is the working order.
15. **First milestone: Planet 1 finished by the owner.**

Consequences of decision 13 to carry into the design:

- Each of the 18 form-and-mode pairs needs a stated role, written in one table before the modes are built.
- If one form is plainly best in a mode, switching stops being a choice, and silencing that form becomes the
  whole difficulty of the stage. The table should give every form at least one job in every mode, even where
  it is the weaker pick.
- The silencing redesign has to be judged against that table, so it comes for approval after the table.

16. **The planet's boss ends the third story mission.**
17. **The repeatable mission picks its mode at random on each visit.** It may include a random boss, but not
    every time.
18. **"Ready for another player" means:** the owner has played the game from start to finish on Normal and
    judges its length and difficulty about right. Other players are asked about difficulty, balance and fun,
    not about faults the owner would have found himself.
19. **The restart lives in this repository on a new branch.**
20. **The game has many systems, each with several planets, and ends when the player controls every planet in
    every system.** There is no ceiling on the number of systems; systems are added until the length is right.

Consequences of decisions 17, 18 and 20 to carry into the design:

- The win condition counts the systems that exist in the build. After every approved system the game can be
  played to an ending, so there is always a finished game of a known size, and the owner's start-to-finish
  run on Normal is possible at any point.
- Decision 18 names a Normal mode, so difficulty modes exist. Normal is the one tuned and approved planet by
  planet; Hard is derived from it afterward and has no place in Phase 1.
- A random boss in the repeatable mission needs a pool of bosses that work outside their home planet, and its
  pay must be counted in the report with the other repeatable income.

Open, for the owner: none that block the design document.

Open, for engineering (Claude's to decide and report under the first tenet):

1. The three-axis play space and the four view adapters, written as a tech design, after the two throwaway tests.
2. The fixed tick, seeded randomness, recorded input and the two bots.
3. The contents and exit criteria of a proving-ground stage.
4. The journal's event list.
5. The per-system economy rule.
6. A route per asset class, the 15-bit conversion step and the placeholder export.
7. The specification of the Acen skill.
