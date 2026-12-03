# Study of the five reference songs

The owner's direction, 2026-12-03: the song skill is to learn from files on his PC. First two,
`G:\My Music\Acen\Trip II the Moon\01 Trip II the Moon.mp3` (9:15) and `02 Obsessed.mp3` (9:05); then three
more from `G:\My Music\Acen\Window In The Sky\`: "Kingdom of Light" (8:14), "Krystal Fairground" (7:04) and
"Monolythikmaniak" (6:40), with "Train on these and the Trip II the Moon tracks and you will have the diversity
to make enough songs for the entire game." He asked for a study of
"the different sections of each song, the different beats and how they continue to come in and layer on each
other, the melodies and harmonies and chords and chord progressions", and "the bass lines very closely as the
bass is critical to get right" (`docs/decisions.md`).

What is taken from them is how they are built: tempo, form, layering, the kind of bass and where it sits, the
harmonic moves. Nothing of theirs is copied: no audio is sampled, and our melodies, riffs, bass lines and drum
patterns are written new, in other keys.

## How it was measured

By program, not by ear: the files were decoded with ffmpeg and analysed with numpy. Tempo from the repeat
times of the onsets; a bar grid from it; per four bars the level in six bands (sub 30 to 70 Hz, bass 70 to 200,
low-mid 200 to 800, mid 800 to 3000, high 3 to 7 kHz, air above 7 kHz); the bass note on every sixteenth from a
long-window spectrum below 140 Hz; the strongest pitch classes per half bar from 180 to 2200 Hz.

**How far to trust it.** Tempo, form, band levels and the bass notes of sections where the bass is loud are
solid. Chord names are good where few instruments play and rough in full sections. Drum patterns could not be
read reliably under the bass and are not claimed here. Both files sit about a tenth of a semitone flat, and
"Obsessed" reads between semitones in places, so its note names are approximate.

## "Trip II the Moon": 104 BPM, centred on F sharp

A bar is 2.31 s; the track is 240 bars. The sixteenth is 144 ms.

| Bars | Time | What plays |
|---|---|---|
| 0 to 7 | 0:00 | A sparse opening, mid and high only |
| 8 to 15 | 0:18 | The riff alone: chords change every half bar, a chord a semitone above the home chord falling onto it |
| 16 to 23 | 0:37 | Hats and light percussion join |
| 24 to 31 | 0:55 | The low end fades up |
| 32 to 39 | 1:14 | The full break lands, on a drone of the home note |
| 40 to 63 | 1:32 | A deep sub joins: one long note a bar, the home note then its fifth below, with a two-step pickup into each bar. Upper layers change every 8 bars |
| 64 to 79 | 2:27 | First breakdown, 16 bars: drums and sub out; held chords, home seventh then a tone lower, with the bass re-struck in a broken rhythm |
| 80 to 95 | 3:04 | The break back in, full |
| 96 to 127 | 3:41 | The bass section, 32 bars: a rolling bass in constant sixteenths, each bar one root jumping between two octaves, over I, V, IV, flat-VII, one bar each. The mid range thins so the bass leads |
| 128 to 151 | 4:55 | The deep-sub groove again, layers building |
| 152 to 167 | 5:51 | Second breakdown, as the first |
| 168 to 191 | 6:27 | Full, a lighter 8 bars, full |
| 192 to 207 | 7:23 | Third breakdown: no bass at all; chords stepping down a tone at a time and back up |
| 208 to 223 | 8:00 | Full, then the deep sub |
| 224 to 239 | 8:37 | The bass alone, then out |

## "Obsessed": 107.7 BPM, minor, darker

A bar is 2.23 s; 244 bars.

| Bars | Time | What plays |
|---|---|---|
| 0 to 31 | 0:00 | A long dark opening: low stabs and held tones, almost no highs, tension from notes a semitone and a tritone from home |
| 32 to 71 | 1:11 | The break enters with a sparse, syncopated bass: short stabs on the home note and its fifth, two bars long. Layers are added every 8 bars |
| 72 to 79 | 2:40 | Everything but bass and drums drops away, and the main bass arrives |
| 72 to 175 | 2:40 | The spine of the track, 104 bars: a rolling sub in constant sixteenths, octave jumps on the same steps of every bar, one root a bar in a four-bar loop that walks down from the home note (home, a tone down, another tone down, then a lift before the turn). It never stops; the song is made by what comes and goes above it |
| 108 to 111 | 4:00 | Again only bass and drums |
| 112 to 135 | 4:09 | A loud chord layer in the low-mid joins |
| 176 to 199 | 6:32 | A lighter stretch, then a breakdown without bass |
| 200 to 231 | 7:25 | Full again, the bass now a broken, syncopated variant |
| 232 to 243 | 8:37 | Out |

## "Kingdom of Light": 119 BPM, major, the brightest of the five

A bar is 2.01 s; 245 bars. Home is a major chord; whole sections move to other major areas (a minor third up,
then a major third down) and come home.

| Bars | Time | What plays |
|---|---|---|
| 0 to 7 | 0:00 | A bright major pad alone |
| 8 to 23 | 0:16 | The bass enters by diving a full octave over one bar and holding a very long sub note under the pad |
| 24 to 31 | 0:48 | An early breakdown, 8 bars, before the drums have really started |
| 32 to 71 | 1:04 | A slow build over 40 bars: the break and percussion, low end mostly from the kick, a layer every 8 bars |
| 72 to 79 | 2:25 | Pads alone; the harmony moves away from home |
| 80 to 103 | 2:41 | Bass stabs in groups of two and three sixteenths with rests between, two bars on home then two a tone below |
| 104 to 127 | 3:29 | The heaviest sub of the track under a sparse bass that rocks between two notes a semitone apart |
| 128 to 175 | 4:17 | Fuller: a busier bass, the stab section again |
| 176 to 195 | 5:54 | A breakdown, then layers return one at a time |
| 196 to 244 | 6:34 | Full, and a long run-out on the bass |

## "Krystal Fairground": 121 BPM, dark, with bright breakdowns

A bar is 1.99 s; 213 bars. The darkest low end of the five: the sub riff sits around 30 to 35 Hz, and the hats
are quiet throughout.

| Bars | Time | What plays |
|---|---|---|
| 0 to 31 | 0:00 | A long opening on a sub drone, layers creeping in |
| 32 to 47 | 1:03 | The break |
| 48 to 63 | 1:35 | A 16-bar breakdown with no sub: an eerie minor figure |
| 64 to 103 | 2:07 | Full. From bar 96 the main bass: a syncopated sub riff of the home note and the minor third above it, with rests, two bars long |
| 104 to 111 | 3:26 | 8-bar breakdown |
| 112 to 127 | 3:42 | Full |
| 128 to 151 | 4:14 | Drops to almost nothing, then the sub riff alone, then the drums rejoin |
| 152 to 167 | 5:02 | A 16-bar breakdown on bright major chords, the opposite of the groove's mood |
| 168 to 212 | 5:34 | Full, then a long thinning out |

## "Monolythikmaniak": 121 BPM, one bass note for the whole track

A bar is 1.99 s; 201 bars.

| Bars | Time | What plays |
|---|---|---|
| 0 to 23 | 0:00 | 24 bars with no bass and almost no highs: two major chords a major third apart, two bars each |
| 24 to 55 | 0:47 | Break and bass land together. The bass is the home note pulsing in sixteenths, almost without a gap |
| 56 to 63 | 1:51 | 8 bars with the sub pulled out |
| 64 to 87 | 2:07 | The bass becomes a one-bar riff on the home note: a run of six sixteenths that leans on the minor third, a gap, a two-note pickup. The rhythm is the hook |
| 88 to 95 | 2:55 | 8-bar breakdown |
| 96 to 135 | 3:11 | The riff again, layers changing every 8 bars, one thinner 8 bars in the middle |
| 136 to 151 | 4:30 | 16-bar breakdown on the opening's two chords |
| 152 to 183 | 5:02 | The bass returns stripped to three notes a bar, then fills back in |
| 184 to 200 | 6:06 | Out |

## What they all do

**Form**
- Everything moves in blocks of 8 bars; sections are 8, 16 or 32 bars.
- The start is one idea alone. Something joins every 8 bars. Drums and bass arrive together, a minute in.
- A long track has two or three breakdowns of 16 bars: drums and sub leave, chords and a quiet figure stay, and
  the return is the fullest moment.
- A second kind of gap is the opposite: everything but bass and drums leaves for 4 or 8 bars.
- The same groove comes back with a different top layer each time; nothing repeats exactly for more than 16
  bars.

**Bass** (the part the owner asked to be studied most closely)
- The low end is the loudest thing in the mix. In full sections the sub and bass bands sit 6 to 11 dB above the
  low-mid and 10 to 15 dB above the mid and high bands. In the old browser-game songs the bass was a quiet
  sine under the chords.
- There are seven kinds of bass across the five songs, and a track uses two or three of them in different
  sections:
  1. **Deep sub, long notes.** One note a bar around 40 to 60 Hz, root then fifth, with a short pickup.
  2. **Rolling bass.** Constant sixteenths on one root a bar, jumping an octave on fixed steps (about six of
     the sixteen), so the octave jumps make a rhythm of their own against the drums.
  3. **Rolling sub.** The same idea an octave lower, as the spine of a whole track.
  4. **Stabs.** Short syncopated notes with gaps, in the build-up before the main bass arrives, or in groups
     of two and three sixteenths as a section's own bass.
  5. **One-note riff.** A one-bar rhythm on the home note with one colour note (the minor third above, or a
     semitone neighbour) and rests. The rhythm is the hook; it can run a whole track and be thinned to three
     notes a bar or filled to constant sixteenths for contrast.
  6. **Dive.** A bass note that falls an octave over a bar and lands on a long held sub: an entrance.
  7. **Sub riff.** A syncopated two-bar riff of root and minor third in the lowest octave, with rests.
- The bass changes root once a bar and no faster, and in two of the five songs it never changes root at all.
  Chords above may move every half bar.
- A bass line is a loop of 1, 2 or 4 bars and is held for 16 to 100 bars.

**Harmony**
- One home note for the whole track: major with a flattened seventh, plain bright major, or minor. A bass
  riff often uses the minor third even under major chords.
- Moves found: a chord a semitone above home falling onto it (the riff); home seventh to a tone below;
  stepping down by tones and back; I, V, IV, flat-VII under the rolling bass; a four-bar minor walk down; two
  major chords a major third apart, two bars each; home to a tone below and back; a whole section moved to
  another major area and home again.
- Mood by contrast: a dark groove gets a bright major breakdown, and a bright song an eerie one.
- Long stretches sit on the home note alone (a drone) while the drums and layers do the work.

**Tempo and time**
- 104, 108, 119, 121 and 121 BPM, everything on a sixteenth grid. The echo is one sixteenth long.
- Openings run from 8 to 32 bars. Breakdowns are 8 or 16 bars and come two to four times in a track; one song
  has a breakdown before its drums have fully arrived.

## What the browser game's songs lacked, measured the same way

- Bass 6 to 10 dB quieter relative to the rest, long notes only, no rolling line of its own timbre.
- Drums made from sine and noise bursts with no grit and no dynamics: every hat the same loudness.
- All layers in from the first bar of a section and a 32-bar form: little arrives or leaves.
