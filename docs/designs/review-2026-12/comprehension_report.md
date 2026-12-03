# Stage 6: Comprehension Test

Target: `docs/designs/chimera-wing-godot-foundations.md`, read alone by a reviewer with no other files.
Both ranges could be paraphrased, so there is no Blocker. 6 Majors, 9 Nits.

## What this proposes

**Feature range (1-658).** Chimera Wing is restarted from scratch as a Windows game in Godot 4.7 at 256 x 224
and 60 ticks per second; the browser game is kept only as reference and placeholder art. Phase 1 proves each
capability as a stand-alone stage the owner approves, revises (three rounds at most) or leaves out. Phase 2
then adds content planet by planet. The core is a windowless simulation driven by one input frame per tick
and a seeded random source. It works in one three-axis play space, drawn by four view adapters (top-down,
side, ring, behind-the-ship). It emits events to a JSONL journal, and a replay bot and a dodge-and-shoot bot
check it. The ship has three forms switchable at any time. A campaign mission is four parts (approach, boss,
approach, boss) sharing one `ShipState`. Art and songs reach a build only through approval pages and a
placeholder/approved registry.

**Detailed range (659-929).** Seven ordered steps, each with a file table and an exit check:

1. Repository move to `legacy/`, project skeleton and test tooling.
2. Documents.
3. Simulation core, all four adapters' arithmetic, input, journal and bots.
4. Ship, top-down stage, HUD, art pipeline, approval pages and playtest report.
5. Side stage and a two-part handover.
6. Ring stage and its handovers.
7. Behind-the-ship stage and a full four-part mission.

## How the existing system works, per this document

The existing game is a JavaScript browser game (`index.html` plus 28 files in `js/`) with a 424-wide screen,
playable from a link on Android. It has top-down and side views and Galaga-style formation stages, on which a
"silencing" mechanic was first built. One global object holds the whole game, the two views branch apart in 46
places, and damage is routed through four functions chosen by a text label. Randomness is unseeded, there are
no tests, and the tuning bots were never saved. The 84-planet campaign (8 to 12 hours) has never been played
through. Sprites are baked in code and backdrops are drawn by shaders. A second project, The Last Shogunate,
is the owner's other Godot game and supplies the process, journal writer, GUT 9.7.1 and tools to be copied.

## Findings

### Major

1. **"The first tenet" is never stated** (lines 97, 228, 448, 457, 594, 706). It decides who may make which
   decision, yet its text lives only in another project's `CLAUDE.md`. Recommended: quote it, or summarize it
   in one sentence, at first use.
2. **"Silencing" is never defined** (lines 148-150, 158, 215, 330-332, 521). The reader does not learn what a
   silenced form cannot do, why the mechanic exists or what it did in the browser game. Recommended: two
   sentences saying what silencing does to the player and what the old cause and restore were.
3. **Step numbers refer to a list the reader has not seen** (lines 55, 158, 301, 464, 611). The only numbered
   list in the feature range is the six items at lines 22-28, where item 3 is the top-down stage, so "tested in
   step 3, before the first stage" reads as a contradiction until line 720. The six items also do not match
   the seven steps: approval pages and the placeholder export are listed under foundations but created in
   step 4. Step 4 needs the role-table page before the stage is built and gives no order within the step.
   Recommended: reconcile the two lists; move the page builder into the foundations or order step 4.
4. **The random repeatable mission is a goal with nothing that builds it** (lines 122-123, 352-353). No file
   in steps 1 to 7 draws parts at random, and no test covers it. Recommended: add the file and test, or move
   the goal to the later-document list.
5. **Thresholds are called "stated" but never stated** (lines 201, 391-392, 817): the share of 20 seeds the
   bot must clear, the "stated time", and the "deliberately hard setting". Recommended: give the values, or
   name the file and the moment they are fixed.
6. **Sign-off checklist item 5 cannot be met as written** (line 413 against 158-159 and 332). `silenced` and
   `restored` have no cause in any stage here, and `flag` needs a key press. Recommended: "every event the
   stage can cause", and say how a bot run covers `flag`.

### Nit

7. **What is carried across parts is given three ways** (lines 118, 215, 333; shields open at 160-162). Use
   one list and mark shields "pending the failure rule".
8. **Actors are not introduced** ("the owner", "Claude", "a session"). One sentence in the Overview.
9. **Names used before they are explained:** The Last Shogunate (line 11), "the brief" (87, 167), "base run"
   and "battleship run" (58).
10. **Terms with no definition:** "Acen music skill", Retro Diffusion, "boss clock", "its three promises",
    "`FUTURE.md` M6 and Later", "special" and "special ammo".
11. **The three forms are named but not described** (109, 324), and the mapping of fire, special and
    transform onto A, B and Select is not given.
12. **"Holds fire" is ambiguous** (380): holding the button down, or withholding fire.
13. **The approach views are each built for one setting only.** Either view is allowed in space or
    atmosphere, but step 6 builds the ring with space fighters and a starfield only, and step 7 builds
    behind-the-ship with ground and a horizon only. Say whether the other pairings are deferred.
14. **The first handover test predates the transition.** `pg_stitch` is in step 5; `transition.gd` arrives in
    step 6. Say the step 5 handover has no transition.
15. **Wording.** Line 382 says the bot reports "whether a hit was unavoidable" without saying how that is
    judged. Alternative T sits between Q and R.
