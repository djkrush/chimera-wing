---
name: acen-songs
description: Write a new song for Chimera Wing in the style the owner chose (early-1990s breakbeat hardcore after five Acen records he supplied), as an arrangement file the sound tool renders, and bring takes to him on a page. Use when asked for a song, a song take, stage or boss music, a jingle, or a change to one.
---

# Writing a song for Chimera Wing

Songs are the owner's call: you write takes, he chooses on a page. Never install a song he has not picked.

Read first, every time:
- `docs/research/acen-study.md`: what the five reference songs do. It is the source of every rule below.
- `docs/designs/phase-b.md` section 4.1: the song file format. `tools/audio/compose.py` (its header): the
  vocabulary for arrangements. `tools/audio/arrangements/acen_a.py`: a worked example.
- `docs/decisions.md`, grep "song" and "music": what he has said about earlier takes. His words outrank this file.

## The one rule that is not about sound

Take the way the reference songs are built; copy nothing in them. No sampled audio. Write your own melodies,
riffs, bass shapes and drum patterns, and put each song on a home note the references do not use (theirs are
F sharp, F and B flat). If a line you wrote turns out to match one of theirs, change it.

## How a song is made

1. Write `tools/audio/arrangements/<id>.py` with one function `song()`. The id is lower case with underscores.
2. `python tools/audio/compose.py tools/audio/arrangements/<id>.py` writes `data/audio/songs/<id>.json`.
3. `python tools/audio/render.py song data/audio/songs/<id>.json` renders it to `tools/out/audio/songs/`.
4. Check it by numbers (below), fix, repeat.
5. Put the takes on a page (`tools/review/build_audio_page.py`; keep the description in `tools/review/pages/`),
   publish it privately, give him the link.
6. Record his answer and his words in `docs/decisions.md`. Delete the arrangements and song files of takes he
   turned down once that is recorded. Only then install what he picked.

You cannot hear. So write from the rules, check the numbers, and say plainly on the page that the take has not
been heard by anyone yet.

## Form

- 104 to 121 BPM: slower is heavier, faster is brighter and more urgent. Echo delay of one step (`15 / bpm`
  seconds; `ECHO_104`, `ECHO_108`). `swing` 0.05 to 0.1.
- The game needs many songs. Make each differ from the others in at least three of: tempo, home note, major or
  minor, kind of main bass, opening, and what the breakdown does. `tools/audio/arrangements/` shows what exists.
- A stage song is a loop of 56 to 72 bars (about two and a half minutes). It plays from its start when a stage
  begins and loops from its start, so the opening must be short (4 to 8 bars) and worth hearing many times.
- Work in blocks of 8 bars. Something arrives or leaves every 8 bars. Never the same 16 bars twice.
- Shape, in some order: a short opening on one idea; the groove (break and the first bass); a hook; the main
  section on the rolling bass, 16 to 32 bars; one breakdown of 8 bars where the drums and the heavy bass
  leave, ending in a riser and a snare roll; the main section again with more on top; a short turn back.
- Use the other kind of gap too: 4 or 8 bars of bass and drums alone.
- A boss or danger song starts darker: 8 bars of low stabs and held tones before the break.

## Bass: get this right first

- The bass is the loudest thing in the song. Write and balance it before anything else.
- Use two or three of the seven kinds, in different sections:
  1. Deep sub, long notes (`subdeep`): one note a bar, root then fifth, a short pickup into the next bar.
  2. Rolling bass (`bassroll`): `roll(low, shape)`, constant sixteenths on one root a bar, about six octave
     jumps in the sixteen steps, on the same steps every bar of a two-bar pair.
  3. Rolling sub (`subdeep` with `roll`): the same an octave lower; double it an octave up, quietly, with
     `bassroll` so small speakers hear it.
  4. Stabs (`bassroll`, short notes and rests) in a build-up, or in groups of two and three as a section's bass.
  5. One-note riff: a one-bar rhythm on the home note with one colour note (the minor third above, even under
     major chords) and rests, on `subdeep` and doubled an octave up on `bassroll`. The whole song may stay on
     it; thin it to three notes a bar or fill it to constant sixteenths for contrast.
  6. Dive: one bar of `subdeep` on a track of its own with `bend` 12 and `bend_t` about three quarters of a
     bar, landing on the first note of the section it introduces.
  7. Sub riff: a two-bar syncopated riff of root and minor third, low, with rests.
- Keep the sub's notes between E1 and D2 (41 to 73 Hz). Below that most speakers have nothing.
- One root a bar at most; a song may keep one root throughout. A bass loop is 1, 2 or 4 bars long and holds
  for at least 16 bars.
- Under a rolling bass, add `subdeep` on the root for 14 steps of the bar. Give bass tracks `drive` 1.5.
- Never put a second low instrument (strings, piano left hand) below C3: it muddies the bass.

## Drums

- Use `kit2` on two tracks: kick, snare, ghosts, toms and crash on one (`drive` 2), hats and ride on the other
  (`drive` 1.5), so each has its own dynamics.
- A break is a two-bar pattern: snare on steps 5 and 13 (counting from 1), kicks syncopated around them, two or
  three ghost snares (`G`) a bar on the weak sixteenths. Write a new pattern for each song.
- Hats carry dynamics: accents (`X`) on the beat, soft hits (`o`) between. A busier section doubles the hats
  to sixteenths; it does not just get louder.
- Crash on the first bar of a section. A fill (toms and a snare run) on a section's last bar. A riser (`Z`)
  with a crescendo snare roll out of a breakdown.

## Harmony and melody

- One home note for the whole song. Major with a flat seventh for bright stage music; minor for dark.
- Moves that belong to the style: a chord a semitone above home falling onto it; home seventh to a tone
  below; I, V, IV, flat-VII or a four-bar minor walk under the rolling bass; two major chords a major third
  apart; a section lifted to a tone below home and back; long stretches on home alone.
- Give the breakdown the opposite mood to the groove: bright major chords in a dark song, an eerie minor
  figure in a bright one.
- A lead melody is singable: mostly steps and chord tones, a rhythm that repeats, one high point per four
  bars, between B4 and B6. Answer a four-bar phrase with a varied four-bar phrase.
- Layers and where they sit: strings pad (C3 to C5, quiet, `gate` 1); piano or stab chords in syncopated
  rhythms (C3 to C5); choir in the breakdown and the last section; bell or electric piano figures in the
  breakdown; a thin pulse shimmer on top of the last section; a hoover on the first bar of a phrase.
- Pan what doubles apart (piano right, strings left, shimmer far left). Bass, kick, snare and lead stay centre.
- Echo send: 0.2 on pads, 0.3 to 0.35 on piano and lead, 0.5 on bells and choir, none on bass or kick.

## Check by numbers before he hears it

- `python tools/audio/render.py check` passes, and `python tools/audio/compose.py --check` passes.
- Peak between 0.55 and 0.7 and nowhere near 1.0 (set the arrangement's `level`).
- In the full sections the sub and bass bands are 6 to 11 dB above the low-mid band and the high band is
  within 8 dB of it. (Measure with a short numpy script: a spectrum per four bars, summed in the bands of the
  study.)
- Every section differs from the one before in at least one layer.
- The loop's last bar leads into its first: end on a fill or a held note that resolves to bar 1.

## Instruments

The first 27 are the browser game's (`python tools/audio/instruments.py` lists all). The second group was made
for these songs: `subdeep`, `bassroll`, `stabmaj`, `stabmin`, `pianobright`, and the break kit `kit2` (letters
K S G H O C Y P, toms T and L, riser Z). A new instrument is added to `build_rave()` in
`tools/audio/instruments.py`, after the existing ones so their random numbers do not move, with a row in
`test/tools/test_audio_instruments.py`.

## Jingles

Stage start, clear and fail are one-shot songs (`loop=False`), 4 to 8 bars, in the stage song's key, with no
rolling bass: brass or lead, a pad, timpani or toms, a crash.
