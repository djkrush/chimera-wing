# The owner's decisions

A journal: newest section last, never rewritten. Grep it. Each entry is a decision Matt made, with the date and
where it was made. **His exact words are quoted only where a record of them exists.** The decisions of
2026-12-02 and 2026-12-03 were made in a brainstorm and two interviews whose transcripts were not kept; they are
recorded here as the brief and the design state them, and marked "(as recorded)". From Phase A on, every entry
carries his words.

Sources: **brief** = `docs/designs/chimera-wing-godot-restart.md`; **design** =
`docs/designs/chimera-wing-godot-foundations.md` (its Alternatives table numbers are given as "alt. N");
**notes** = `docs/designs/playtest-notes-2026-10.md`; **M4**, **M5** = the browser game's interviews, in
`legacy/FUTURE.md`.

## Before the restart: rules from the browser game that still stand

| Date | Decision | Source |
|---|---|---|
| 2026-10 | No upgrades in flight: gun levels are bought, never earned while flying. | M4 (as recorded) |
| 2026-10 | A radio message freezes the stage until the player presses a button, so messages are kept few. | M4 (as recorded) |
| 2026-10-11 | Side-view bosses are very long ground fortresses, never navy ships, flown over in passes; the finale is a base with double-helix towers. | M5 (as recorded) |
| 2026-10-11 | Boss parts that change the fight are kept: a weak point that opens, guns that stop while a part is loose, a hidden bonus. Points only. "Frantic" parts dropped. | M5 (as recorded) |
| 2026-10-11 | Second forms for bosses from the second galaxy on; the first galaxy's bosses stay single-form. | M5 (as recorded) |
| 2026-10-11 | Boss guns fire readable, fixed programs with scripted volleys. | M5 (as recorded) |
| 2026-10-11 | Bosses never escape; a PASSES bonus pays for finishing in few passes. | M5 (as recorded) |
| 2026-10-11 | Kept: color chains (points only), one kill-count challenge per gun, a NO DAMAGE bonus per leg. | M5 (as recorded) |
| 2026-10-11 | Dropped: twin bosses, ordered locks, earning the special in flight, grazing, timed pickups, hidden secrets, collisions that cost a gun level, fair homing changes, a boss in a band. | M5 (as recorded) |
| standing | Art direction: Robotech for ships, enemies and portraits; Truxton for mechanical detail; Space Battleship Yamato and Star Destroyers for capital ships; machines only. | `legacy/CLAUDE.md` |
| standing | The science must be real epigenetics; invent no biology. | `legacy/CLAUDE.md` |

## 2026-12-02: the restart brainstorm (brief; as recorded)

| # | Decision |
|---|---|
| 1 | Restart in Godot 4.7, not a port and not a restructure of the browser game. Windows only until a release candidate. (alt. 1, 2, 3) |
| 2 | The first tenet opens the new `CLAUDE.md`, keeping "done means merged". |
| 3 | Branches `develop` and `main`. Claude pushes `develop` when all tests pass; `main` moves on the owner's word. "Claude never pushes" was rejected. |
| 4 | Menus, modes and boss runs are approved on their own before the first planet is built. (alt. 4) |
| 5 | Modes: 1942-style top-down, U.N. Squadron-style side-view, Gyruss-style ring, Afterburner-style behind-the-ship; a ground-base boss run and a battleship boss run, in space or atmosphere. No Galaga-style stages. (alt. 6) |
| 6 | Three forms in all modes. Silencing is redesigned. |
| 7 | Carrier takeoff and landing, and the star map with spinning planets, are required. |
| 8 | The journal and the playtest report mark repeatable missions. |
| 9 | One planet, then one system at a time, each approved; length is set by playtesting. |
| 10 | Hulls and guns start small and grow per system. |
| 11 | The story keeps Voss and Mira and the epigenetics theme, with new characters and new research. |
| 12 | Current art may be used as placeholders. Blender first; Claude asks for Retro Diffusion money when it will make a difference. Acen-derived music from a skill. The Last Shogunate's music styles were rejected. (alt. 19, 21) |
| 13 | Forms have a role per mode; the player can switch between all three in every mode. |
| 14 | The build order is Claude's to set. |
| 15 | First milestone: Planet 1 finished by the owner. |
| 17 | The repeatable mission picks its mode at random on each visit; it may include a random boss, not every time. |
| 18 | "Ready for another player" means the owner has played the game from start to finish on Normal and judges its length and difficulty about right. |
| 19 | The restart lives in this repository on a new branch. A new repository was rejected. (alt. 25) |
| 20 | The game has many systems of several planets and ends when the player controls every planet in every system; systems are added until the length is right. |
| - | R-Type as the side-view model rejected: U.N. Squadron and Carrier Air Wing. (alt. 7) |
| - | Dropped outright: commando and on-foot pilot stages, first-person exploring, the generational RPG, squadron management, the pilots' lounge. (alt. 8; notes 6, 7, 8, 14, 15, 16, 17, and the first-person part of 4 and 13) |

Brief decisions 8 (three story missions, one boss, one repeatable mission per planet) and 16 (the boss ends the
third story mission) were replaced the next day: see below.

## 2026-12-02 and 2026-12-03: the drafting and review interviews (design; as recorded)

| Decision | Design |
|---|---|
| A planet is four separate missions, each with briefing, hangar, takeoff and landing: fighters in space, the space boss, the defending forces in the atmosphere, the base. Two bosses a planet. | alt. 9, 10; note 13 |
| Ring and behind-the-ship missions have no boss. | alt. 11 |
| The screen is 256 x 224 with square pixels: not 424 x 240, not a tall screen for some modes, not stretched to 4:3. | alt. 12, 13, 14 |
| Each mode is its own phase, signed off before the next begins. | alt. 5 |
| No rough throwaway versions of the ring and behind-the-ship modes. | alt. 33 |
| Silencing and TET capsules come after the Planet 1 milestone. | alt. 15 |
| One simple special in the milestone. | alt. 16 |
| Two guns per form at the milestone: the CHIMERA's own three and a second for each, chosen in Phase E. | alt. 17 |
| The art route is chosen by a small test (Phase C). Retro Diffusion only if the test picks it, RD Lite first. | alt. 18, 19 |
| The sound tool and the Acen skill come before the first mode sign-off. | alt. 20 |
| No hard limit on revise rounds; a check-in page after three. | alt. 22 |
| The shop and the star map are not in the Planet 1 milestone. | alt. 23 |
| The browser game is merged into `main` and pushed before it is tagged. | alt. 24 |
| The Last Shogunate's tools and journal are a reference only; nothing is copied. | alt. 26 |
| Form roles: the Fighter is strong but fires forward only; the Guardian spreads and attacks the ground but is much weaker per attack; the Battloid is very strong but only as direct focused fire on bosses. | section 6 |
| Side-view bosses stay ground fortresses in the restart. | notes 3, 12 |
| The ring mode is in the style of Gyruss: the ship flies a circle and fires toward the center. | notes 4, 25 |
| The hangar is in the Planet 1 milestone with two guns per form. | note 1 |
| The restart has no weapon levels earned in flight; difficulty is set by playtesting from the first mode. | note 23 |
| Enemies that linger and keep shooting are carried into the top-down mode's design. | note 26 |
| Shots and effects are hidden when the ship lands. | note 19 |
| Notes 2, 5, 9, 10, 11, 18, 20, 21, 22, 24 are candidates for after the Planet 1 milestone; note 24 becomes a memory check on the Godot build. | notes |

## 2026-12-03: Phase A

| Decision | His words |
|---|---|
| Phase A's instructions: engineering, tooling, tests and structure are Claude's calls, made and reported; creative, style, spending, sign-offs and `main` are his. | "Work under the first tenet from the start: engineering, tooling, tests and structure are your calls, so make them and report them. Creative, style, spending, sign-offs and the main branch are mine, so bring those to me." |
| Gaps in the design. | "If the design is wrong or silent on something, do not guess silently. Engineering gaps: decide, write the decision into docs/tech-design.md, and tell me. Anything creative or about money: ask me." |
| Go-ahead to merge `major-gameplay-improvement` into `main`, push both, tag `js-final`, push the tag and create `develop`. | Chose "Run them all" when shown the six commands. |
| Where every idea from `legacy/FUTURE.md` and the playtest notes stands: the whole proposal in `docs/roadmap.md` "Ideas" is confirmed, all four groups unchanged. That includes the four drops Claude proposed: hazards (F37), checkpoints inside a stage (F30), cloud saves (F73), and the browser game's tuning notes as reference only (F74). | On the page "Chimera Wing Idea Placement" (https://claude.ai/artifact/MnZScMKzwdWTzsmbA7oVTT): "K1: Agree with all of these / K2: Agree with all of these / K3: Agree with all of these / K4: Agree with all of these" |

## Waiting on the owner

The live list is `docs/roadmap.md` "Open".

## 2026-12-03: Phase B, the sound tool's first page

Page: "Chimera Wing sound tool: first listen" (https://claude.ai/artifact/5pfpFhBYXxKuqE7fUNdRSX; description
`tools/review/pages/phase-b-first-listen.json`). His answers, as pasted:

| Card | What it asked | His answer |
|---|---|---|
| S1 to S6 | Six effects (Fighter shot, spread shot, enemy destroyed, form change, ship hit, ship destroyed), the new tool beside the browser game | "Sounds the same", all six |
| M1 | The browser game's mission song, once through, tool beside browser | "Sounds the same" |
| M2 | The same song as a seamless loop, played twice | "The join is clean" |
| Q1 | Accept the tool's sound and go on to songs and effects | "Not yet (say what is wrong)" |

His words on Q1: "The quality of that music is not good enough. Now that we are using GoDot the skill should
train from these songs: G:\My Music\Acen\Trip II the Moon\01 Trip II the Moon.mp3, G:\My Music\Acen\Trip II the
Moon\02 Obsessed.mp3. These songs are not the same as the original Acen songs under copyright and can be used to
train the new skill. Study the different sections of each songs, the different beats and how then continue to
come in and layer on each other, the melodies and harmonies and chords and chord progressions, and study the
bass lines very closely as the bass is critical to get right."

Later the same day, while the study was under way: "Also study these songs. Train on these and the Trip II the
Moon tracks and you will have the diversity to make enough songs for the entire game. G:\My Music\Acen\Window In
The Sky\Acen - Window In The Sky - Kingdom of Light.mp3, ... Krystal Fairground.mp3, ... Monolythikmaniak.mp3"

What follows from it:

| Decision | Note |
|---|---|
| The tool reproduces the browser game's sound: accepted for the effects and for how a song is played and looped. | S1 to M2 |
| The browser game's songs are not the standard for the new game's music. New songs must be better. | Changes the design's section 13 for music; recorded in `docs/designs/phase-b.md` section 10 |
| The song skill learns from the five files he named, the bass above all, and is to supply the songs for the whole game. | Done as `docs/research/acen-study.md` and `.claude/skills/acen-songs/SKILL.md` |
| (Claude's reading, not his words) "Now that we are using Godot" means the music need not keep to the browser game's instruments. | Ten instruments were added on that reading; the page of new takes asks him to confirm it |

## 2026-12-03: Phase B, the three new takes

Page: "Chimera Wing music: three new takes" (https://claude.ai/artifact/RBDn8xpAKuhuPVJSmjUMQy; description
`tools/review/pages/phase-b-new-takes.json`). His answers, as pasted:

| Card | His answer |
|---|---|
| A (104 BPM, bright) | "Wrong direction \| I need to approve the instruments that are used because the melody in this song is not ok. The bass is also distorted and that is not the sound I am looking to use. The drum instruments are also very poor. I am not trying to reproduce the sound quality of the original game. See if you can learn anything from The Last Shogunate around how that game found quality instruments." |
| B (108 BPM, dark) | "Right direction, needs work \| I need to approve the instruments that are used because the melody in this song is not ok. The rolling sub is very good. There is still a lot of distortion on the bass kicks. The bass is also distorted and that is not the sound I am looking to use. The drum instruments are also very poor. I am not trying to reproduce the sound quality of the original game. See if you can learn anything from The Last Shogunate around how that game found quality instruments." |
| C (120 BPM, one bass note) | "Right direction, needs work \| Bass is distorted and drums are all wrong. The instrument for the melody is not ok." |
| Q1, the bass | "Loud enough, but the sound of it is wrong \| The bass gets distorted. It needs to duck under the kick drum and the kick drum should also not be distorted." |
| Q2, the drums | "Too thin or too clean \| Too thin and patterns need improvement. Drum instruments used need to be reconsidered. Also the songs should layer drum tracks like the songs used for training." |
| Q3, the instruments | "New instruments are not fine. Don't try to create the old game sound and instead focus on making different versions of the songs that you were trained on at similar tempos with similar breaks/progressions" |

With the answers: "Train with these instead of the originals. They shouldn't be tagged with anything.
\"C:\Users\matth\Downloads\Training Music\" . remember that we don't want to copy these songs or melodies but want
to learn how to make songs that sound like them in the important ways. The skill needs to be able to create a new
song on the spot so the game doesn't have to re-use any songs but also has the same feel to it as the player
progresses. The Last Shogunate also was able to make down-tempo, ambient, progressive, and drum and bass versions
of any song idea. This game will need a skill or set of skills that can do the same."

| Decision | Note |
|---|---|
| He approves every instrument before it is used in a song. | The page "Chimera Wing music: choose the instruments" |
| The music is not to have the old game's sound quality. No distortion on the bass or the kick; the bass ducks under the kick; drums are fuller, real, and layered in several tracks. | Take A is dropped (its files are deleted); B and C are to be redone on approved instruments |
| Take B's rolling sub is "very good". | Kept as an idea |
| The training material is the five untagged files in `C:\Users\matth\Downloads\Training Music`. Learn how they are built; copy no song or melody. | They are the same five recordings already studied (same lengths and tempos); `docs/research/acen-study.md` now names them Track 01 to 05 |
| New songs keep to the training tracks' tempos, breaks and progressions. | Q3 |
| The game needs a new song for each place, written on the spot, with one feel throughout; and down-tempo, ambient, progressive and drum and bass versions of any song idea, from a skill or a set of skills. | Not built yet: `docs/roadmap.md` "Now" |
| (Claude's reading) "See if you can learn anything from The Last Shogunate" is leave to use its method, not its files: recordings from the public-domain VCSL library layered with clean synthesis, a hall reverb, ducking under the kick. | Written new in `tools/audio/hifi.py` and `tools/audio/engine.py` |

## 2026-12-03: Phase B, the instruments

Page: "Chimera Wing music: choose the instruments" (https://claude.ai/artifact/ExBbymjqkGuJyA1wtbowhT; description
`tools/review/pages/phase-b-instruments.json`). His answers, as pasted:

| Card | His answer |
|---|---|
| KICK | "I have marked the ones I approve in the notes \| kick_real and kick_deep are acceptable" |
| SNARE | "I have marked the ones I approve in the notes \| snare_crisp, snare_flat, and snare_clap are acceptable" |
| SUB | "I have marked the ones I approve in the notes \| sub_round is perfect" |
| MOVING | "I have marked the ones I approve in the notes \| bass_pluck, bass_fm, and bass_square are all acceptable" |
| MELODY | "I have marked the ones I approve in the notes \| grand, piano_fm, vibes, glock, lead_saw, and lead_soft are all approved" |
| CHORDS | "I have marked the ones I approve in the notes \| grand, pad_saw, and pad_warm are all approved" |
| ALL (several together) | "This is the quality I want" |

**Approved instruments** (the list in code is `hifi.APPROVED`; `tools/audio/compose.py` refuses a song that uses
anything else, and a test checks this list against it):

| Job | Approved |
|---|---|
| Kick drum | `kick_real`, `kick_deep` |
| Snare drum | `snare_crisp`, `snare_fat`, `snare_clap` |
| Deep sub bass | `sub_round` ("perfect") |
| Moving bass | `bass_pluck`, `bass_fm`, `bass_square` |
| Melody | `grand`, `piano_fm`, `vibes`, `glock`, `lead_saw`, `lead_soft` |
| Chords | `grand`, `pad_saw`, `pad_warm` |
| Percussion (Claude's reading, below) | `ghost`, `hh`, `hh_soft`, `hh_open`, `shaker`, `tamb`, `conga`, `handclap` |

Claude's readings, not his words:

- "snare_flat" is `snare_fat`: the page had no snare of that name, and the fat snare is the only one it could be.
  Asked back in the session's report; if it is wrong the snare comes out.
- Percussion: the ghost snare, the three hi-hats, the shaker, the tambourine and the conga were heard only
  inside "Several together", of which he said "This is the quality I want", and the hand clap inside
  `snare_clap`. They are used on that footing.
- Not approved, so not used: `kick_synth`, `snare_rim`, `sub_pure`, `epiano_fm`, `stab_major`, `stab_minor`;
  `piano_fm` for chords (he named it for melody only).
- Not heard by him yet, so not used: `cym_crash`, `cym_ride`, `tom_real`, `cowbell`. They are on the songs page.

## 2026-12-03: Phase B, three songs with versions, and the effects (waiting)

Two pages are with him; his answers go here.

- "Chimera Wing music: three songs and four versions" (https://claude.ai/artifact/Gt6NyD6cZWfGzDGrtnP8GQ; description
  `tools/review/pages/phase-b-songs.json`): takes B, C and D as breakbeat songs, take B as down-tempo, ambient,
  progressive and drum and bass, four percussion sounds, and whether the four styles are the set he meant.
- "Chimera Wing: the sound effects the first stages need" (https://claude.ai/artifact/1ud593hGrc3txjumQLDjz6; description
  `tools/review/pages/phase-b-effects.json`): for each effect keep, remake cleaner or wrong sound; two new
  effects (Battloid laser, the bomb) with two takes each.
