# Roadmap

What is done, what is waiting on the owner, and what is next. A new session reads "Now" and "Open" first.

## Now

- **Phase A is done** (2026-12-03; the owner confirmed the idea placement the same day): the browser game is closed out at `js-final` and moved to `legacy/`; the
  Godot project, the test command, the build, the approval-page builder and the documents exist.
- **Phase B, sound, is under way** (started 2026-12-03; plan `docs/designs/phase-b.md`, section 10 for what
  changed after the first page). Built: the sound tool (`tools/audio/`), which matches the browser game sample
  for sample; the study of the owner's five reference songs (`docs/research/acen-study.md`); the Acen song skill
  (`.claude/skills/acen-songs/SKILL.md`); ten new instruments; arrangements (`tools/audio/compose.py`).
- **The owner's answers so far** (`docs/decisions.md`): the tool plays effects and songs as the browser game
  did; the old music is "not good enough"; the first three new takes had the wrong sound (distorted bass and
  kick, poor thin drums, a bad melody instrument). He approves every instrument, wants nothing of the old
  game's sound quality in the music, liked take B's rolling sub, and wants the bass to duck under the kick and
  the drums layered.
- **His instrument picks** (2026-12-03, `docs/decisions.md`): two kicks, three snares, the round sub
  ("perfect"), three moving basses, six melody instruments, three for chords; the layered clip is "the quality I
  want". Built on them the same day: the approved list in code, the kept recordings, song ideas and five styles
  (`tools/audio/styles.py`), the measuring tool, the two skills (`acen-songs`, `song-versions`), takes B, C and
  D, and take B in four other styles.
- **His answers so far to the song pages** (2026-12-03, `docs/decisions.md`): the songs are close ("perfect
  except the snare", "very good. It just needs mixing"); he does the mix himself, on mixing pages; he wants a
  vault of several songs in every style, each marked candidate, rework or scrap. The first-stage effects are
  all chosen.
- **His verdicts on the first 35 songs** (2026-12-03, `docs/decisions.md`): 18 candidates (ambient 4,
  progressive 5, trance 4, techno 4, down-tempo 1), 6 reworks (every surviving breakbeat and drum and bass
  song), 11 scrapped and deleted. His mixes are in each idea's `mix`. His notes: the second drum rhythm must be
  a very different rhythm, as loud as the first, and line up perfectly; the intro was too slow (start with the
  bass in full swing, end on the same loop); the songs sound alike because they share instruments (try piano
  for bells, several pianos).
- **His verdicts on the second round** (20 songs, `docs/decisions.md`): 6 more candidates (takes I and J in
  ambient, progressive, and take I in trance and techno); all six reworks and every other breakbeat, down-tempo
  and drum and bass song scrapped. **The vault: 24 candidates** (ambient 6, progressive 7, trance 5, techno 5,
  down-tempo 1). No breakbeat or drum and bass song has survived two rounds.
- **His word the same day:** stop making breakbeat and down-tempo songs; ambient, progressive, trance and techno
  are the styles. Both are off the skills; drum and bass is retired with them (`styles.RETIRED`).
- **Chosen and installed (2026-12-03):** Progressive B for the top-down stages and Trance E for the side-view
  stages of planet 1, Ambient G for the carrier's menu screens; the seventeen effects. The snip and click snares
  are approved. `python tools/audio/install.py --check` holds `assets/audio/` to `data/audio/chosen.json`.
- **Phase B's exit check is met** (walked in `CHANGELOG.md`): effects and the two stage songs chosen on pages,
  installed and approved; the fixed short song renders to the same samples twice.
- **Also installed (2026-12-03):** the main menu song (the browser game's title, ported) and the browser game's
  own stage start, victory and game over jingles, which he preferred to new ones. Looping songs are installed as
  a first pass from silence followed by the loop (he heard a click at the start of a loop played from its top).
- **Waiting on the owner (not part of the exit check):** that the menu song (the old title's bars as 32 bars with
  a build-up and a breakdown, its piano riff moved onto the beat) is now in time
  (https://claude.ai/artifact/8kQhjZmb6tDogBLhv9b2SJ).
- **To check next session:** `compose.echo_at(bpm)` halves a three-sixteenth echo to one and a half sixteenths
  below 188 BPM, so echoes fall between the sixteenths in every style. He approved 26 songs with it, so it is
  not changed; raise it with him before writing new styles. Air and the choir are approved;
  drum and bass is retired (his word, 2026-12-03).
- **For Phase D's music player:** play a song from the start of its file and let Godot loop it (the import
  file holds the loop offset); never start a loop from the middle without a short fade.
- **Left for the next session (upkeep, not the owner's):**
  1. Clean-up (decision B27): remove the breakbeat and drum and bass style code and their tests (retired
     2026-12-03; down-tempo stays while take G's is a candidate), the second instrument group, `drive`, and the
     turned-down clean instruments with their tests. The song pages before the mixer (`phase-b-songs*.json`)
     no longer build and are records only.
  2. The Python suite takes about 200 seconds, most of it rendering: cache renders by a hash of the song file.
- **Next: Phase C**, not started. It begins with its phase plan.

## Open

Waiting on the owner:

| # | What | Where he answers | Needed by |
|---|---|---|---|
| O1 | Which instruments the music may use | The page "Chimera Wing music: choose the instruments" | Now: Phase B waits on it |
| O2 | The first songs, and the first sound effects | Phase B pages, after O1 | Before Phase F's sign-off |
| O3 | The art route (Blender, the existing sprites, Retro Diffusion), and the font | Phase C page | Before Phase F's art |
| O4 | The second gun for each form; the special's details and uses | Phase E page | Phase E |
| O5 | Whether the ring and behind-the-ship modes are first judged on stand-in art | Chat | Start of Phase H |
| O6 | How short takeoff and landing are, and whether they can be skipped | Chat or a page | Phase J |
| O7 | Silencing, redesigned | A page | Phase L |
| O8 | The economy's unit (a rule per system is proposed) | Chat | Phase L |

Claude's, not yet done:

| # | What | When |
|---|---|---|
| C1 | Research 1943 and add it to `docs/research/shooters.md` | Before Phase F's plan |
| C2 | Research Gyruss and Afterburner | Before Phase H's plans |
| C3 | Decide which approach mode comes first, ring or behind-the-ship | After Phase G |
| C4 | A memory check on the Godot build (playtest note 24) | Phase K, and at each later sign-off |

## Phases

| Phase | What | Status |
|---|---|---|
| A | Foundations: close out the browser game, project, documents, approval pages | **Done 2026-12-03** |
| B | Sound: the offline sound tool, sound effects, the Acen song skill, first songs chosen | **Under way**: tool, study and skill built; instruments with the owner for approval |
| C | Art test: the CHIMERA Fighter three ways, to choose the art route; the font | |
| D | Simulation core, with a ship flying on screen (a first look for the owner, not a sign-off) | |
| E | The ship: three forms, a second gun per form chosen, one special | |
| F | Top-down mode, signed off | |
| G | Side-view mode, signed off | |
| H | Ring mode and behind-the-ship mode, one at a time | |
| I | Earth's two bosses: the battleship in orbit and the HISTONE BUNKER | |
| J | Briefing with the Voss and Mira story, hangar, carrier takeoff and landing with save, title screen and pilot choice | |
| K | Earth's four missions assembled: **the Planet 1 milestone, played by the owner** | |
| L | A pause in planet building: rebalance, silencing and TET capsules, more specials, shop, star map, repeatable missions | |

Each phase's goal and exit check are in the design. Sign-off outcomes are recorded here as they happen.

## Ideas

Every idea in `legacy/FUTURE.md` (F) and in the playtest notes of September and October 2026 (P), with where it
stands. **Status: confirmed by the owner on 2026-12-03, every row as written** (`docs/decisions.md`). Rows marked
"Decided" were his before that day; rows marked "Proposal" were Claude's and are now his too. A proposal that
says "offered on a plan page" is still his to take or leave on that page. P numbers are the notes' own.

Three places: **a phase** (A to K, the road to the Planet 1 milestone), **Phase L** (the pause right after
it), **after the milestone, unscheduled** (a candidate, with no date), or **dropped**.

### In a phase before the milestone

| ID | Idea | Place | Note |
|---|---|---|---|
| P1 | Hangar: choose the loadout for a mission | Phase J | Decided. Two guns per form. "Each ship may excel at different mission types" waits for more hulls (F15) |
| P3 | Side-view boss should not look like a beached battleship | Phases G and I | Decided. Ground fortresses |
| P4a | More mission types: "Galaxian circle play" | Phase H | Decided. The ring mode, Gyruss style |
| P4b | More mission types: trench run | Phase H | Proposal: a trench is a stage theme for the behind-the-ship mode, raised on that mode's plan page |
| P13 | Space battle, then sky battle, then land battle | Phases H to K | Decided. The four missions of a planet. The "exit ship" part is dropped |
| P19 | Hide shots and effects when the ship lands | Phase J | Decided |
| P21a | Boss art as good as the carrier's | Phase I | Proposal: the quality bar for Earth's two bosses, judged on their art pages |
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
| F19 | Ground fortresses flown in passes (M5) | Phases G and I | Proposal: the simple side-view boss is short, one pass; passes arrive with the HISTONE BUNKER |
| F21 | Boss parts that change the fight: weak point, loose part, hidden bonus (M5) | Phase I | Proposal: offered on each boss's plan page |
| F23 | Readable turret programs and scripted volleys (M5) | Phases F, G and I | Standing rule |
| F24 | PASSES bonus (M5) | Phase I | Proposal: shown when the HISTONE BUNKER is built; what it pays waits for Phase L |
| F33 | Acetylated (gold) enemies: faster, fire more | Phase F | Proposal: offered on the top-down plan page as the theme's first enemy variant |
| F41 | Hand-written briefings | Phase J | The design gives every mission its own briefing; Earth's four are written in Phase J |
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
| F15 | More hulls and the gun ladder (M4) | Decided: hulls and guns grow per system |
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
| F30 | Checkpoints inside a stage | Proposal: drop. Missions are 2 to 5 minutes and a failure restarts at the briefing |
| F73 | Cloud saves | Proposal: drop. The game is offline with no network |
| F74 | The browser game's tuning notes: the "to revisit" lists of M2 to M5, the stats patch, its price tables, the rear rail gun | Proposal: reference only. The restart tunes from its own bot and your play |
| F75 | The 424 x 240 widescreen field, the three-galaxy map of 84 planets, saves from the browser game | Decided: the restart is 256 x 224, grows system by system, and reads no old saves |
