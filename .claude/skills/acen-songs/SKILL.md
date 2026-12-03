---
name: acen-songs
description: Write a new song for Chimera Wing on the spot, in the style the owner chose (early-1990s breakbeat hardcore after five training tracks he supplied), as a song idea the sound tool plays on his approved instruments, and bring takes to him on a page. Use when asked for a song, a song take, stage or boss music, a jingle, or a change to one. For another mood of an existing song (down-tempo, ambient, progressive, drum and bass) use song-versions.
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

## His verdicts (2026-12-03): these outrank every rule below

- **He approves every instrument before a song uses it.** The list is `hifi.APPROVED` (and
  `docs/decisions.md`); `compose.py` refuses a song that uses anything else. A new instrument goes to him on an
  audition page first.
- **Not the old game's sound.** Clean instruments and the clean chain only. Nothing driven, nothing clipped.
- **The bass ducks under the kick**, and neither is distorted.
- **Drums are real, full and layered** on three or more tracks, like the training tracks.
- The rolling sub (the sub itself playing the moving line) was "very good". The quality of the instrument
  page's "Several together" clip is "the quality I want": the styles keep its balance.
- **Copy nothing.** Learn from the training tracks how songs are built; never take a tune, riff, bass line or
  drum pattern from them or from any other song. No sampled audio. If a line you wrote turns out to match one
  you know, change it.

## How a song is made

1. Write `tools/audio/arrangements/<id>.py`: an `IDEA = Idea(...)` and `def songs(): return [breakbeat(IDEA)]`.
   The id is small letters with underscores. `take_d.py` is the model.
2. `python tools/audio/compose.py --all` writes `data/audio/songs/<id>.json` (never edit that file). It refuses
   an idea that breaks a rule and says which.
3. `python tools/audio/measure.py data/audio/songs/<id>.json` must print no PROBLEM line.
4. `python tools/test_fast.py test/tools` (a test fails if two ideas are too alike).
5. Put the takes on a page (`tools/review/build_audio_page.py`; description in `tools/review/pages/`), publish
   it privately, give him the link. Say on the page that nobody has heard the take: you cannot hear.
6. Record his answer and his words in `docs/decisions.md`. Delete the arrangements and song files of takes he
   turned down. Only then install what he picked.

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
- **riff:** the rhythm of the chord stabs, one bar, off the beat: three to five hits, none where the snare is
  (steps 5 and 13).
- **beat:** the break, two bars: snare (`S`) on steps 5 and 13 always; kick (`K`) on step 1 and two or three
  syncopated places (never both of steps 5 and 13); one to three ghost snares (`G`) a bar on weak sixteenths.
  The second bar varies the first. Write a new one for every song.
- **sounds:** kick, snare, moving bass and melody instrument for this song, from the approved list. Vary them
  between songs. `piano_fm` is approved for melody only.

What the breakbeat style does with it (64 bars, about two and a quarter minutes, a seamless loop): an opening
on the chord rhythm with a soft sub; the break with a long sub and hats; the main section on the rolling sub
with shaker, tambourine and conga, the pad, then the tune; eight bars of bass and drums alone with claps; a
breakdown on the turn with pads, bells and a snare roll; the main section again with the answer, then the tune
with everything. Something arrives or leaves every eight bars.

## When the style itself must change

A new kind of place (a boss, a title screen, a jingle) may need a form the styles do not have. Add a style
function to `tools/audio/styles.py` beside the others rather than writing one song by hand: the next song of
that kind then costs twenty lines too. Rules for any style:

- Approved instruments, no `drive`, every bass track `duck` 0.5 to 0.7 and no echo on bass or kick.
- Three drum tracks or more from one kit `hifi.kit_name(kick, snare)`: kick, snare and ghosts; hats; shaker,
  tambourine, conga; claps in the fullest sections. Hats carry dynamics (`X` accents, `o` soft hits).
- The sub stays between E1 and D sharp 2 (`styles.low`); nothing else below C3.
- Something arrives or leaves every 8 bars; `measure.py` says when it does not.
- A looping song's last bar leads into its first (a fill, or a held note that resolves).
- Pan what doubles apart (piano right, pad left, bells far left); bass, kick, snare and tune stay centre.
  Echo and reverb on tune, keys and bells; reverb on pads; none on bass.
- Jingles (stage start, clear, fail): `loop=False`, 4 to 8 bars, in the stage song's key, no rolling bass.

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
