# Changelog

Newest first. One entry a phase or a sign-off; small fixes are in the git log.

## 2026-12-05: the phases re-planned for two missions a planet (Matt approved the plan)

The order is now G, I, J, K, H, L, each phase keeping its letter. Earth is ORBIT PATROL ending in METHYL PICKET and
a side-view mission ending in the HISTONE BUNKER, which Phase G builds itself. Bosses are no longer a phase; Phase I
is METHYL PICKET's longer fight, guns left at 8. Ring and behind-the-ship come after the milestone, each with a
boss. ORBIT PATROL stays near 3 minutes. The table and exit checks are in `docs/roadmap.md`; his words in
`docs/decisions.md`.

## 2026-12-05: Phase F, the top-down mode (done: Matt approved it on build 4D8B900)

ORBIT PATROL, a 1943-style top-down stage of two and a half minutes that ends in METHYL PICKET, a capital ship
flown over in passes until destroyed. `Top-Down Stage.cmd` starts the whole mission and `Top-Down Boss.cmd`
starts at the boss; the stage list starts either with any guns, and its BOSS switch flies the patrol alone.

- **Exit check, item by item:**
  1. Matt has approved the stage's plan page: yes, 2026-12-04 (`docs/decisions.md`).
  2. The sign-off list of section 12: forms and guns, an enemy for each bullet kind, with its boss and without,
     every play event written, the replay, bot and budget tests, and everything loaded approved: met by the
     evidence on the page. HUD, pause, defeat and clear: tests pass, his to judge in play.
  3. His outcome recorded: yes. "OUTCOME: Approved" on the page "Chimera Wing: sign-off of ORBIT PATROL"
     (https://claude.ai/artifact/W2B8mHFwvZtKKn3jGPyrkM), 2026-12-05, build 4D8B900. Provisional, as every mode's
     is, until it has been played inside a real Earth mission.
- **The stage:** seven kinds of enemy on `legs` paths, 26 filler groups so something is always coming in, a red
  squadron that drops one shield when destroyed whole, a carrier plane that launches fighters.
- **The boss:** a hull 480 long (his Slab 3, redrawn by RD Pro) with eleven guns and a bridge made in Blender, each
  firing a fixed program. At the hull's end the ship comes about where it is, with a backflip and half twist in
  every form, and fights back down the hull. A part that is hit flashes and sounds. Engine flames by Blender.
- **Controls since Phase E:** R takes the next form and L the one before, in place of Select; a change back plays
  the forward change's frames in reverse. Two red squadrons each drop a shield when destroyed whole.
- **The ship since Phase E:** no armor plate; the laser is a charge laser (a press charges it half a second, then
  one long beam; held, one every half second); the gun pod is held only by the Battloid.
- **Around it:** the HUD and its PAUSE, FAILED and CLEAR panels, with MUSIC and SOUND volumes kept between runs;
  the stage list; frame capture; stage shortcuts; the journal reader and the playtest report page; the budget
  test (0.71 ms of 2.0 in the build); the sign-off page builder.
- **Art and sound:** all by Blender but the boss's hull. Retro Diffusion spent in this phase: $2.68 on 22 hull
  pictures, all kept in `tools/art/bought/boss_hull/` (the vault); balance $8.10.
- **Tests:** everything but the bots in about 25 seconds (was 231).
- **His change to the whole game, 2026-12-05:** every mission ends in a boss; a planet is two missions, space then
  planet; ring and behind-the-ship missions get bosses too. The phases after G are still to be re-planned for it.

## 2026-12-04: Phase E, the ship (done: Matt approved it on build 40C13CD)

The CHIMERA has its three forms, two guns for each, and its special. `Play Chimera Wing.cmd` starts a proving
stage, `fixture_ship`, after a LOADOUT screen that picks each form's gun.

- **Exit check, item by item:**
  1. Matt has picked the second gun for each form and settled the special on a page: yes, on "Chimera Wing: the
     second guns and the special" (https://claude.ai/artifact/JzXqx9oCZz1hE3K1mP45KX); his words are in
     `docs/decisions.md`.
  2. All three forms, all six guns and the special work in the fixture stage: yes. The stored recordings of
     `fixture_ship` hold all three forms, a kill by each of the six guns and the special going off, and a test
     checks that they do (`test/replays/test_replays.gd`).
  3. Unit tests pass: yes; the full suite ends RESULT: PASS.
- **Forms:** Fighter (fast, small), Guardian (spread from the nose and both arms), Battloid (slow, one armor plate
  that takes a hit and mends in 10 seconds). Select changes form; the change is drawn over 12 ticks.
- **Guns:** twin cannon and vulcan (the gun pod was tried in build 1B680DD and dropped at his word); 3-way spread
  and helix wave; piercing laser and shotgun. After his notes on that build the spread fires half again as fast
  and the shotgun hits harder and reaches further. Damage is on a
  doubled scale (the plain enemy has 4 hit points).
- **The special:** a bomb, two uses a mission: every enemy bullet removed, 24 to everything on screen, the ship
  safe for 45 ticks.
- **His notes on build 0B56BB6:** no ground targets in top-down stages; a spark and a sound when an enemy is hurt
  and not destroyed; a change of form is animated (a stand-in by code until the ship's art has the frames).
- **Also at his word:** the build number is on screen under PAUSE and on the LOADOUT screen; every new build adds
  its heading to `Playtest Notes.md`.
- **The plan**, `docs/designs/phase-e.md` (all 27 of the browser game's guns; the gun format). Engineering
  decisions: `docs/tech-design.md` section 16, E1 to E21.
- **Not his yet:** sounds for the three second guns and the plate (each borrows an approved sound for now).

## 2026-12-04: Phase D, the simulation core (built; a first look is with Matt)

There is something to fly: `Play Chimera Wing.cmd` starts a proving stage where the CHIMERA Fighter flies, fires
its twin cannon and destroys one kind of enemy. It is a first look, not a sign-off, on placeholder art.

- **Exit check, item by item:**
  1. A fixture stage with one enemy type runs from a bot-made recording with no window and reproduces its stored
     event list: yes (`test/replays/test_replays.gd`, three recordings, seeds 1 to 3).
  2. The same run with the drawing attached gives the same list: yes (`test/integration/test_stage_with_drawing.gd`).
  3. The purity test passes: yes (`test/unit/test_sim_purity.gd`).
  4. `Play Chimera Wing.cmd` starts a build showing a ship that flies, fires one gun and destroys the enemy: yes
     (the build was started and a frame saved from it with the bot flying; a kill is in its journal).
  5. That build goes to the owner as a first look: sent with a "what to try" list.
- **The simulation** (`scripts/sim/`): plain objects that advance one tick from one input byte, with one seeded
  random source and their own collision test. No nodes, clock, files or `Input` in it; a test scans for them.
- **Data** (`data/ship/`, `data/enemies/`, `data/stages/`): the Fighter, the twin cannon, one enemy, two paths, one
  firing pattern, the fixture stage. Every format with an example is in `docs/designs/phase-d.md`.
- **Recordings and play events:** a recording is the seed, the stage, the ship and one input byte a tick; beside
  it is the list of play events it must reproduce. `python tools/make_replays.py` re-makes the stored ones.
- **The bots:** the replay bot, and a policy bot that dodges, lines up and holds fire. On seeds 1 to 20 it clears
  the fixture stage every time with three shields and 13 times of 20 with none.
- **The journal:** a `develop` build writes one JSON line an event into `play/build/journal/`, each with the clock
  time, from its own thread. F flags a moment; F9 saves the flight so far as a recording.
- **Which file an id means** is one table, `data/art/asset_map.json`; `python tools/art/registry.py --stage <id>`
  lists what a stage loads and, with `--approved-only`, fails on any placeholder.
- **On screen:** the placeholder Fighter with its banking frames, the placeholder enemy, the approved font and
  sounds. Shots, explosions and the star backdrop are plain blocks and dots until their art exists.
- **Controls, at Matt's word the same day:** on an SNES pad B fires and A is the special; his own pad, which
  reports those two swapped, has its layout in `data/input/pad_bindings.json`.
- **Upkeep on the way:** the converter no longer folds a dark navy into gray (the roadmap's listed fault).
- **The phase plan**, `docs/designs/phase-d.md`. Engineering decisions: `docs/tech-design.md` section 16, D1 to D16.

## 2026-12-04: Phase C, the art test (done: the route is Blender, the font is the browser game's)

- **Matt picked Blender** for ships and enemies, on the page with the Blender take and the existing sprite.
- **The Retro Diffusion pictures were made afterward, at his word:** four RD Lite pictures, $0.20, balance $10.98
  before and $10.78 after; on the page as takes 3a to 3d. Blender stands unless he picks again.
- **`tools/art/rd.py` now matches the live service:** a request becomes a job that is polled; `fetch` saves a
  paid job at no cost and `recent` lists the account's jobs. A paid job is never sent twice.
- **Exit check, walked again:** he has picked the route on the one page: yes, Blender, with two of the three
  takes in front of him (the third was offered with its cost and he chose without it). He has approved or
  rejected the font: approved. Both recorded: yes (`docs/decisions.md`).

- **Matt's answers, 2026-12-04:** the font is approved and installed (`assets/font/font.png`); yes to four Retro
  Diffusion pictures (about $0.20) once the balance is on the page; he picks the route after seeing them. The
  pictures wait on `RD_API_KEY` being set on his PC.

- **With Matt:** "Chimera Wing: the art route and the font" (https://claude.ai/artifact/DuACSctLzsMbq5qzmwZe9x): the CHIMERA Fighter from Blender and the
  existing sprite, each alone and in a browser-game screenshot at x1 and x4; the Retro Diffusion take's cost,
  not made; the font.
- **Exit check as it stood on 2026-12-03:** the owner has picked between the three takes on one page: not yet (two takes are
  on the page; he agreed to the third and will pick after seeing it; it waits for a key on his PC, so the balance
  can be read). He has approved or rejected the font: yes, approved. Both recorded: the font yes, the route when
  he picks (`docs/decisions.md`).
- **The starting art is across:** `python tools/legacy_export/import.py` opens the browser game in a hidden
  browser and writes the CHIMERA (three forms from above, twelve banking frames, three side views), Earth's seven
  enemies (above and side, two engine frames) and the font sheet into `assets/placeholder/`: 46 sprites, all
  `placeholder` in the registry, and the font.
- **The converter**, `tools/art/snes_convert.py`: any picture to 15-bit, 5-step ramps, solid or absent, with an
  outline on request; `--check` faults a picture that breaks the rules, and a test runs it on every picture in
  `assets/`.
- **The Blender take:** `python tools/art/blender_chimera_test.py` builds the Fighter from simple shapes, renders
  it from above and converts it to 33 x 33.
- **Retro Diffusion:** `tools/art/rd.py` reads the key only from `RD_API_KEY`, and `make` refuses without
  `--yes`. Nothing was requested and nothing spent. The key is not set on this PC, so the balance is unknown.
- **The page builder:** `tools/review/build_art_takes.py`.
- **The phase plan**, `docs/designs/phase-c.md`, with what the code proved wrong in the design's notes: banking
  frames are not 15-bit as the browser game makes them (snapped on import); the existing Fighter has 33 colors.
- **Upkeep on the way:** `docs/tech-design.md` held two copies of itself and is one again; textures now import
  with no color written into absent pixels (`project.godot`); the roadmap's Phase B rows are closed.
- Engineering decisions: `docs/tech-design.md` section 16, C1 to C18.

## 2026-12-03: Phase B, sound (done: exit check met, everything chosen and installed)

- **The first planet's music is chosen and installed:** Progressive B for top-down stages, Trance E for
  side-view stages, Ambient G for the carrier's menus; with the seventeen chosen effects they are in
  `assets/audio/`, approved in the registry (`tools/audio/install.py`, `data/audio/chosen.json`).
- **Exit check, item by item:** the effects for the first stages chosen on an approval page: yes (the effects
  page, all seventeen). One song each for the top-down and side-view stages chosen on approval pages: yes
  (mixer pages; his words in `docs/decisions.md`). The chosen files are in `assets/audio/` and marked approved:
  yes (`test/unit/test_audio_assets.gd`, `test/tools/test_audio_install.py`). A fixed short song renders to the
  same samples twice: yes (`test/tools/test_audio_render.py`, two separate processes).
- **The main menu song and the jingles are chosen and installed too:** the browser game's title, ported onto
  approved instruments, and its own three jingles (he preferred them to new ones). Looping songs now start
  from silence and run into their loop; the mixing page loops without the small gap it had.
- **Air and the choir are approved; drum and bass is retired.** The menu song has a piano hit on its first beat,
  at Matt's word.
- **With Matt, earlier:** [the main menu song](https://claude.ai/artifact/8kQhjZmb6tDogBLhv9b2SJ) (the old title ported and remixed) and [the stage jingles](https://claude.ai/artifact/BhMpZAxM4NWDeCZQtgAMay).
- **Matt's verdicts on the second mixer round:** six more candidates (24 in the vault: ambient 6, progressive 7,
  trance 5, techno 5, down-tempo 1); every breakbeat, down-tempo and drum and bass song of both rounds but one
  is scrapped and deleted. On his word, breakbeat and down-tempo are retired (drum and bass with them): new
  songs are ambient, progressive, trance and techno.
- **Matt's verdicts on the first 35 songs:** 18 candidates for the game (ambient 4, progressive 5, trance 4,
  techno 4, down-tempo 1), 6 to rework, 11 scrapped and deleted; his mixes are in the songs. Built in answer: the
  second drum rhythm is now a different beat, as loud as the first and locked to it; breakbeat and drum and bass
  songs start with the bass in full swing and end on the same four bars; an idea can name its instruments by
  part, so songs stop sounding alike (pianos in place of bells); two new piano-led songs, takes I and J. With
  Matt: [the six reworks](https://claude.ai/artifact/GJ5Nqh6u7RbLX81oUv9Hsm), [Take I](https://claude.ai/artifact/R5w5BdHrWJW8bMQ7KENsJh), [Take J](https://claude.ai/artifact/C8EuCtu69TQvkaij5VQ5JT).
- **The mixing page** (`tools/review/build_mix_page.py`): Matt sets the level of every track of a song and mutes
  what he does not want, because Claude cannot hear. **The vault's first 35 songs**: five ideas (takes B, E, F, G,
  H), each as breakbeat, down-tempo, ambient, progressive, trance, techno and drum and bass, on five mixing
  pages, for him to mark candidate, rework or scrap.
- **From his third round of notes:** only the break kit of the five new kits was kept, and is used across
  styles; two tight single-layer snares sized from his reference tracks; no snare in techno; every song opens
  and ends on kick and bass alone; two drum rhythms on two kits in breakbeat and drum and bass; the Acen piano
  trick (the tune walked on the piano, then in chords, then a change of key) as an option; air and a choir.
- **Matt's verdict on the second songs page:** take B "could work for the game" once the drums are fixed; C and
  D wrong direction; the break 3 semitones down; the dark sweep and two drum-machine hats approved. Built in
  answer: five drum kits made the way The Last Shogunate's were, a Techno style measured from his own folders,
  two new songs (E and F). With Matt: "Chimera Wing music: the Shogunate drum kits, Techno, new songs" (https://claude.ai/artifact/WCkHtW8jhPYB9yM4DmcynH).
- **The first-stage sound effects are chosen** (`docs/decisions.md`): every one kept as the browser game's, with
  the new `laser` for the Battloid and the new `bomb` for the special.
- **Matt's verdict on the first songs:** right direction, none chosen. Built in answer: every song starts on a
  solid beat with a simple tune, chords come later on a sweeping synth (no piano chords), the bridge has no
  drums; each drum track does one small thing and there are no fills; the break can be pitched down
  (a kit track's `pitch`); drum and bass at 160 BPM; a sixth style, trance at 128 BPM.
- **With Matt:** "Chimera Wing music: darker drums, sweeping chords, six styles" (https://claude.ai/artifact/9QeAjkc3drs6jaLXeUdwjt).
- **Matt approved the instruments** (`docs/decisions.md`): two kicks, three snares, the round sub, three moving
  basses, six melody instruments, three for chords. The list is enforced in code; the approved recordings are
  in the repository (`tools/audio/samples/`, 3.3 MB).
- **A new song on the spot, and versions of any song:** a song is now a short idea played by a style
  (`tools/audio/styles.py`). Five styles: breakbeat (the game's main one), down-tempo, ambient, progressive,
  drum and bass. Two skills: `acen-songs` writes a new idea, `song-versions` makes versions and adds styles.
- **Songs are checked by numbers** with `python tools/audio/measure.py`.
- **With Matt:** takes B, C and D and take B's four versions ("Chimera Wing music: three songs and four
  versions", https://claude.ai/artifact/Gt6NyD6cZWfGzDGrtnP8GQ); the first stages' effects with a new laser and bomb ("Chimera Wing: the sound effects the
  first stages need", https://claude.ai/artifact/1ud593hGrc3txjumQLDjz6).
- **The phase plan**, `docs/designs/phase-b.md`: what the browser game's sound engine is, what the tool must
  reproduce, the song and effect formats, the tests, and what the code proved wrong in the design's notes.
- **The sound tool** (`tools/audio/`): the browser game's 27 instruments, its voice (slide, bend, vibrato, swell,
  envelope), its echo and its output chain, rebuilt offline. `python tools/audio/render.py` turns a song file or
  an effect into audio; the same data always gives the same samples.
- **Measured against the browser game** (`tools/audio/legacy_capture.py`, which captures its sound in a hidden
  Chrome): every instrument and every fixed-pitch effect matches sample for sample (1.0000), the seven songs at
  0.999 or better.
- **The data:** the browser game's 26 effects in `data/audio/sfx.json`; its seven songs as a test fixture.
- **Pages of sounds:** `tools/review/build_audio_page.py`. The first one, six effects and the mission song each
  beside the browser game's own sound, is with Matt: "Chimera Wing sound tool: first listen"
  (https://claude.ai/artifact/5pfpFhBYXxKuqE7fUNdRSX).
- **Matt's answer to the first page:** every effect and the song sound the same as the browser game and the
  loop's join is clean; the music itself is "not good enough", and the skill is to learn from reference songs
  he named, two and then three more (`docs/decisions.md`).
- **The study** of those five songs, measured bar by bar: `docs/research/acen-study.md`. The bass is the loudest
  thing in them and comes in seven kinds; layers arrive every 8 bars; there are breakdowns and stretches of
  bass and drums alone.
- **For better songs:** ten new instruments (deep sub, rolling bass, rave stabs, a bright piano, a grittier
  break kit), note dynamics, swing and track saturation in the song format, and arrangements
  (`tools/audio/compose.py`, `tools/audio/arrangements/`) so a long song can be written and changed safely.
- **The Acen song skill:** `.claude/skills/acen-songs/SKILL.md`.
- **Three new takes**, A (104 BPM, bright, rolling bass), B (108 BPM, dark, rolling sub) and C (120 BPM, one-note
  bass riff), are with Matt on the page "Chimera Wing music: three new takes"
  (https://claude.ai/artifact/RBDn8xpAKuhuPVJSmjUMQy).
- **Matt's answer to the takes:** A wrong direction, B and C the right direction but the sound wrong: distorted
  bass and kick, poor thin drums, a melody instrument that is "not ok". He approves instruments himself, and the
  music is not to have the old game's sound quality. Take B's rolling sub is "very good". Take A is deleted.
- **Clean instruments** (`tools/audio/hifi.py`): real recorded drums, pianos, vibraphone and glockenspiel from
  the public-domain VCSL library, and undistorted synth basses, leads and pads; a clean output chain with a
  hall reverb and no compressor; the bass ducks under the kick; drums in layered tracks.
- **The instrument page** is with Matt: "Chimera Wing music: choose the instruments"
  (https://claude.ai/artifact/ExBbymjqkGuJyA1wtbowhT). Songs wait on his picks.
- Still to come in this phase: his instruments; the takes redone on them; the skills that write a new song on
  the spot and make down-tempo, ambient, progressive and drum and bass versions of an idea; his choice of
  songs; the effects for the first stages; installing what he chooses.
- Engineering decisions: `docs/tech-design.md` section 16, B1 to B16.

## 2026-12-03: Phase A, foundations

The restart in Godot 4.7 begins. Nothing is playable yet.

- **The browser game is closed out.** `major-gameplay-improvement` merged into `main` (a fast-forward), both
  pushed, tagged `js-final`. `develop` is cut from that tag.
- **The browser game is in `legacy/`**, unchanged, and still runs from `legacy/index.html`.
- **The Godot project** opens at 256 x 224 to a blank screen: Compatibility renderer, 60 ticks a second, whole
  number scaling, nearest filtering, pixel snap. GUT 9.7.1 is the test runner.
- **Tests from the first commit:** `python tools/test_fast.py --changed` and `tools/test.sh`, each ending in one
  line, `RESULT: PASS|FAIL|HUNG`.
- **A Windows build:** `python tools/export_build.py`, run by `Play Chimera Wing.cmd`.
- **Approval pages:** `tools/review/build_page.py` builds one self-contained page from a short description.
- **The art registry** (`data/art/registry.json`) starts empty.
- **Documents:** `CLAUDE.md` (opens with the first tenet), `README.md`, `docs/process.md`, `docs/roadmap.md`,
  `docs/decisions.md`, `docs/rules.md`, `docs/tech-design.md`, `docs/GDD.md`, `docs/art-audio.md`,
  `docs/research/shooters.md`, `Playtest Notes.md`.
- **The design documents and the two reviews** are in `docs/designs/`.
- **Idea placement confirmed by Matt** the same day: where every idea from `legacy/FUTURE.md` and the playtest
  notes stands (`docs/roadmap.md` "Ideas"), agreed as proposed on the page "Chimera Wing Idea Placement" (https://claude.ai/artifact/MnZScMKzwdWTzsmbA7oVTT).
  Phase A's exit check is complete.
- Engineering decisions made on the way: `docs/tech-design.md` section 16.
