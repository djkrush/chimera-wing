---
name: acen-songs
description: Write a new song for Chimera Wing on the spot, in the styles the owner kept (ambient, progressive, trance, techno; the idea's writing learned from early-1990s breakbeat hardcore after five training tracks he supplied), as a song idea the sound tool plays on his approved instruments, and bring takes to him on a page. Use when asked for a song, a song take, stage or boss music, a jingle, or a change to one. For another mood of an existing song (ambient, progressive, trance, techno) use song-versions.
---

# Writing a song for Chimera Wing

Songs are the owner's call: you write takes, he chooses on a page. Never install a song he has not picked.

A song is an **idea** played in a **style**. The idea is the part you write new every time, about twenty lines:
home note, chords, a four-bar tune and its answer, a bass shape, a chord rhythm, a drum break. The style
(`tools/audio/styles.py`) is the same for every song, which is what gives the game one feel: the form, the
layering, the instruments, the balance. The game never needs to reuse a song: each place gets a new idea.

Read first, every time:
- `docs/decisions.md`, grep "song", "music" and "Approved instruments": his words outrank this file.
- `tools/audio/styles.py` (its header and `Idea`), and the ideas that exist: `tools/audio/arrangements/*.py`.
- `docs/research/acen-study.md` when a rule below needs its reason: what the five training tracks do.

## Styles in use (the owner, 2026-12-03)

"Stop making downtempo and breakbeat songs. The progressive, trance, techno, and ambient are the only ones that
work other than the ones I already approved." New songs are made in **ambient, progressive, trance and techno
only**; `versions(IDEA)` gives those four. Breakbeat, down-tempo and drum and bass are retired
(`styles.RETIRED`): after two rounds every such song was scrapped but take G's down-tempo, which stays. Their
code remains only until it is removed; do not make songs in them, and read what this file says about them
(two drum rhythms, the breakbeat form) as history.

## His verdicts (2026-12-03): these outrank every rule below

- **He approves every instrument before a song uses it.** The list is `hifi.APPROVED` (and
  `docs/decisions.md`); `compose.py` refuses a song that uses anything else. A new instrument goes to him on an
  audition page first.
- **Not the old game's sound.** Clean instruments and the clean chain only. Nothing driven, nothing clipped.
- **The bass ducks under the kick**, and neither is distorted.
- **Drums sound like an EDM record, not a live drummer.** Each drum track is minimal and does one job (kick;
  snare; hat; shaker; conga; clap); the depth is the tracks together. No fills, no snare rolls, no ghost notes
  (a fill made take D sound "more like U2 Bloody Sunday than an EDM song"). A section ends by the kick and
  snare stopping for half a bar.
- **Recorded drums alone "sound too much like a live drummer".** Of five kits built the way The Last
  Shogunate's were he kept one, the break kit (`kick_dnb`, `snare_dnb`, `hat_dnb`), and wants it used across
  genres: "Each kit can work in other scenarios." A layered snare or clap sounded to him like "an echo/chorus
  effect": a snare is one tight sound, "almost like a click", or "a scissor cut". Techno has no snare at all.
- **A song starts clean:** "a clean bass line and bass kick and then lead into the hats and snare when
  appropriate". Never the tail of a cymbal: every style opens with four bars of kick and bass alone and ends
  with one (`a.only(OPENING, ...)`), so nothing rings over the loop's restart. Of breakbeat and drum and bass
  he then said "The intro is too slow. The end of the song is what the intro should sound like with the bass
  already in full swing. End each song with the same loop that the song uses in the start": those two open on
  kick and the whole bass line and end on the same four bars (`LOOP`).
- **Two drum rhythms on two kits** in the songs near 100 BPM and in drum and bass: one starts, the other blends
  in, a break with no beats, the second comes back alone, both together, and the loop restarts on the first.
  Never where the kick is on every beat (house, progressive, trance, techno). The second "needs to have a very
  different rhythm to the original", be as loud (a quiet one "you don't notice until it is by itself"), and
  "the drums must line up perfectly or it will sound like a DJ in a trainwreck mix": `styles.second_rhythm`
  picks from `RHYTHM_TWO` (no snare on beats 2 and 4, every hit on an eighth) a pattern with no kick or snare
  a sixteenth from the same drum of the first rhythm.
- **Chords complement a melody; they are never by themselves.** The Acen piano trick: the piano walks the tune
  in single notes, then plays the same phrase with chords added, then the key changes altogether. It is
  `trick=True` on an idea and works in every style. **Do not use it on every song**: on about two in five.
- He turned takes C and D down as "wrong direction" without saying why. What they shared and take B lacks: a
  major or riff-led idea with gaps in the bass (C), a tune in short equal notes (D). Take B, which "could work
  for the game", is minor, on a constant rolling sub, with a tune of long and short notes. Start from that.
- **The break is pitched down:** in the training tracks the drums are a fast break played slow, "dark and deep
  and sloshy". A kit track's `pitch` (semitones below zero) does it; `styles.BREAK_PITCH` holds his choice.
- **A song starts on a solid beat**, never on a cymbal or a hat alone, with a simple melody. Chords and harmony
  come later, to add depth. The bridge may drop to an ambient section with no drums.
- **No piano chords** ("the sharp piano attack"): chords are on a sweeping synth or a pad. The piano may play a tune.
- **A sound he approved alone can fail in a song** (`piano_fm` did). Put a new sound on a page both alone and
  inside a take, as `hifi.WAITING` allows, and say on the page that it is not approved.
- The rolling sub (the sub itself playing the moving line) was "very good". The quality of the instrument
  page's "Several together" clip is "the quality I want": the styles keep its balance.
- **Copy nothing.** Learn from the training tracks how songs are built; never take a tune, riff, bass line or
  drum pattern from them or from any other song. No sampled audio. If a line you wrote turns out to match one
  you know, change it.

## Jingles and installing

The stage start, clear and fail jingles are the browser game's own (`data/audio/legacy/`): he heard new ones in
the stage songs' keys and said "I like the originals more. The are punchy and to the point." Do not rewrite them.
When he chooses a song, add it to `data/audio/chosen.json` with what it is for and run
`python tools/audio/install.py`; never copy a file into `assets/audio/` by hand. A looping song is installed as
a first pass from silence followed by the loop, so it starts clean ("It needs to start smooth and loop smooth").

## How a session of this skill goes: it always ends on mixer pages

He cannot use a song you mixed, because you cannot hear; and he builds a library, not one song at a time ("We
kept a vault of all unused assets to pull from"). So every run of this skill produces:

- **several different songs**: three to five new ideas with a range of homes, tempos, bass shapes, melodies
  and instruments. He said the first five "all sound very similar" because they shared instruments, and asked
  for piano instead of bells and for several pianos: give each idea its own `sounds` for the tune (`melody`),
  the answering line (`answer`) and the repeating notes (`figure`), and do not repeat a set;
- **each in every style in use** (`versions(IDEA)`: ambient, progressive, trance, techno), unless he asked for one genre, in which case four or five ideas in that genre;
- **on mixer pages**, one page an idea (`python tools/review/build_mix_page.py`; model description:
  `tools/review/pages/mix-take_i.json`), where he sets every track's level and marks each song **candidate for
  the game, rework or scrap**.

Steps:

1. For each idea write `tools/audio/arrangements/<id>.py`: an `IDEA = Idea(...)` and
   `def songs(): return versions(IDEA)`. The id is small letters with underscores. `take_i.py` is the model.
   After his verdicts, name the styles he kept (`versions(IDEA, ["ambient", "techno"])`), delete the scrapped
   song files, and write his levels into `mix`. A song he marked Candidate is never changed again except by
   his word: change a rework through a per-style key (`"dnb/answer": "grand"`) so its candidates stay as he heard them.
2. `python tools/audio/compose.py --all` writes `data/audio/songs/<id>.json` and `<id>_<style>.json` (never
   edit those). It refuses an idea that breaks a rule and says which.
3. `python tools/audio/measure.py --all` must print no PROBLEM line.
4. `python tools/test_fast.py test/tools` (a test fails if two ideas are too alike).
5. Build the mixer pages and publish each folder's files: `index.html` and one sound file a song under
   `stems/` (`files.json` lists them; about 90 MB an idea, so two publish calls: a call takes 64 MB).
   Open one locally first (`python -m http.server` in the page's folder) and press "Load and play". Give him the links. Say on the page what
   is on trial and that nobody has heard any of it.
6. Record his verdicts and words in `docs/decisions.md`. Put his levels into the idea:
   `mix={"breakbeat": {"shakes": 0.5, "claps": 0}}` (percent / 100; 0 removes the track), rebuild, and the song
   is mixed. Scrapped songs: delete the arrangement (or drop the style from `versions`). Reworks: change and
   bring back. Candidates and everything unused stay in `data/audio/songs/`: that is the vault.
7. Only a song he has chosen for a place in the game is installed.

## Writing the idea

Decide these first, and make each differ from every existing idea (the test asks for three differences; aim
for all): home note, major or minor, tempo, bass shape, chord rhythm, chords.

- **home, minor, bpm.** Any home but F sharp, F and B flat (the training tracks'). 104 to 121 BPM: slower is
  heavier, faster is brighter and more urgent. Minor for dark places and bosses; major with a flat seventh for
  bright ones.
- **chords:** four, a bar each, looping under the whole main section. Moves that belong to the style: home to
  a tone below and back; I, V, IV, flat-VII; a four-bar minor walk (Am F G Em); two major chords a major third
  apart; three bars on home and one away. Keep them plain: triads, the odd seventh.
- **turn:** four chords for the breakdown, the opposite mood: bright major chords in a dark song, an eerie
  minor turn in a bright one. End it on a chord that pulls back to the first chord.
- **motif:** the tune, four bars. Singable: mostly steps and chord tones, one rhythm that repeats bar to bar
  with the notes moved to the new chord, one high point, notes of two steps and longer with a held note to
  end. Between A4 and A5 mostly, never outside A3 to D6. A rest is part of a tune.
- **answer:** four bars that reply: the same rhythm turned upside down, or started high and falling where the
  motif rose, ending on the home note or its fifth, held.
- **bass:** two bars of 16 steps on one note (`L`), its octave (`H`), and colour notes: the minor third (`T`,
  right even under major chords), the fifth (`F`), the flat seventh (`S`); `.` rests. This is the most
  important line in the song; it is played by the sub itself and doubled an octave up. Two families:
  a *roll* (constant sixteenths, about six octave jumps, on the same steps in both bars but for one or two) or
  a *riff* (six to nine notes a bar with rests, one colour note, the second bar a small variation). Start
  both bars on `L`.
- **riff:** a chord rhythm, one bar, off the beat: three to five hits, none where the snare is (steps 5 and
  13). Only styles with plucked chords use it (trance); the breakbeat style holds its chords.
- **beat:** two bars of kick (`K`) and snare (`S`) lanes, minimal: snare on steps 5 and 13; kick on step 1 and
  one to three syncopated places, four a bar at most. The second bar varies the first by one kick. Write a new
  one for every song.
- **trick:** `True` for the piano trick, on some songs only. It suits a tune of clear separate notes.
- **sounds:** the `kick` and `snare` of the song's second drum rhythm (recorded ones: the first rhythm is
  always the break kit), the moving `bass`, and the `melody` instrument, which carries the tune in every
  style. All from the approved list. Vary them
  between songs. He found the saw lead "too edgy" at the top of a full mix: prefer `lead_soft`, vibes or glock.

What the breakbeat style does with it (64 bars, about two and a quarter minutes, a seamless loop): four bars
of kick and the whole bass line; the first rhythm with the tune thinned to its main notes; the second rhythm
blends in; the main section with the whole tune and the dark sweep, then conga and claps; a bridge on the
turn with no drums (pads, air, choir, bells); the second rhythm back alone with the bass; both again with the
answer; eight bars a tone up (with the trick); the opening four bars again. The drums are pitched
3 semitones down.

## When the style itself must change

A new kind of place (a boss, a title screen, a jingle) may need a form the styles do not have. Add a style
function to `tools/audio/styles.py` beside the others rather than writing one song by hand: the next song of
that kind then costs twenty lines too. Rules for any style:

- Approved instruments, no `drive`, every bass track `duck` 0.5 to 0.7 and no echo on bass or kick.
- Four drum tracks or more, one job each, two letters at most on a track, named for what they are (`kick`,
  `snare`, `hats`: the names are what he sees on the mixer). The kick is on bar one, step one; the first four
  bars and the last are kick and bass alone. A bridge of 8 bars or more has no drums. No fills or rolls.
- Every sound that is on trial, and anything he might not want (air, choir, shaker, claps), on a track of its
  own, so he can mute it.
- Chords held on a sweep or pad, never struck on the piano.
- The sub stays between E1 and D sharp 2 (`styles.low`); nothing else below C3.
- Something arrives or leaves every 8 bars; `measure.py` says when it does not.
- A looping song's last bar leads into its first (a fill, or a held note that resolves).
- Pan what doubles apart (piano right, pad left, bells far left); bass, kick, snare and tune stay centre.
  Echo and reverb on tune, keys and bells; reverb on pads; none on bass.
- Jingles (stage start, clear, fail): `loop=False`, 4 to 8 bars, in the stage song's key, no rolling bass.

## Sizing a sound from his references

When he describes a sound ("a scissor cut", "almost like a click") and points at his music, measure it there
before building it: decode a dozen tracks with ffmpeg, find the beat, and compare the bars' beats to isolate
the sound (how the snares were sized: 30 to 130 ms long, 800 Hz to 3.2 kHz). His folders: the five training
tracks in `C:\Users\matth\Downloads\Training Music`; `G:\My Music\Matt 2022.*` with `Techno`, `Prog` and
`Tech House` inside. Measure traits across many tracks; copy nothing from any one.

## Checking without ears

- `measure.py`: no PROBLEM lines (not turned down, loud enough, the loop meets, the low end leads, every
  8 bars differ). In full sections the sub and bass bands sit 6 to 11 dB above the low-mid.
- Read the idea aloud as note names against its chords: every long note is a chord tone; no leap wider than
  an octave; the answer ends where the motif can begin again.
- What cannot be checked: whether it is good. Say so on the page.

## Instruments

`python tools/audio/hifi.py` lists every instrument with `approved`, `waiting` (not yet heard by him) or `no`.
To offer a new one: add it to `build()` in `tools/audio/hifi.py` under a name the first bank does not use, put
it on an audition page, and only on his yes add it to `APPROVED`, run `python tools/audio/hifi.py --keep`
(copies its recordings into `tools/audio/samples/`) and list it in `docs/decisions.md`.
