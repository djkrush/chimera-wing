# Phase B plan: sound

Written 2026-12-03 by the session that builds Phase B, after reading `legacy/js/audio.js` whole (648 lines)
and, as a guide only, The Last Shogunate's `tools/music_audition/sdsp.py`.

The goal and the exit check are the design's and are not changed:

*   **Goal.** An offline tool that produces the game's sound effects and songs as audio files, sounding like
    the browser game; the Acen skill; the first effects and songs chosen by the owner.
*   **Exit check.** The owner has chosen, on approval pages, the sound effects for the first stages and one
    song each for the top-down and side-view stages; the chosen files are in `assets/audio/` and marked
    approved; a fixed short song renders to the same samples twice.

Nothing here changes the technical plan.

## 1. What the browser engine is

`audio.js` is three things in one file, and the tool keeps them apart:

1.  **A sample bank**: 27 short instrument samples, synthesized at 32 kHz when the page starts and passed
    through a BRR encoder and decoder (the SNES's 4-bit sample format), so each carries that format's grain.
2.  **A voice and an output chain**, built from the browser's Web Audio nodes: a voice plays one sample at a
    changing rate under an envelope; voices are panned and summed; one echo is shared by everything; the sum
    goes through a low-pass filter, the browser's compressor and a master volume.
3.  **Data**: 26 sound effects (each a few voices) and 7 songs (tracks of note tokens), plus the functions
    (`arrange`, `beat`, `hits`, `riff`...) that build the songs' note strings bar by bar.

The tool reproduces 1 and 2 in Python and reads 3 as data files. Part of what the owner heard is the
browser's own behaviour, not the game's code; where that is audible the tool reproduces it (section 2.5).

## 2. What the tool must reproduce

### 2.1 Synthesis helpers

| Helper | What it does |
|---|---|
| `cycle(amps)` | One 2048-point cycle from harmonic amplitudes (plus a wrap point) |
| `saw(n, roll)`, `pulse(duty, n)` | Harmonic lists: `1/k^roll`; `sin(pi k duty)/k` |
| `white(n)` | Uniform noise, -1 to 1, from the random source |
| `len(t)` | Seconds to samples, rounded to a multiple of 16 (a BRR block) |
| `addOsc(d, tab, hz, vol, vib, ph)` | Adds a table oscillator with linear interpolation; `vib` wobbles the rate at 5 Hz; `ph` is the starting phase |
| `addPartial(d, hz, vol, tau, drop, dropT)` | Adds a decaying sine whose pitch can sag from `hz (1 + drop)` |
| `filter(d, type, f, q, loop)` | RBJ biquad, low-pass, high-pass or band-pass; `loop` runs it once first so a looped sample stays seamless |
| `shape(d, fn)`, `mixIn(d, s, vol)` | Multiply by a function of time; add another buffer |
| `brr(d)` | 16-sample blocks; per block the best of 4 prediction filters (filter 0 only for the first block) and of 2 shifts, by least squared error; 4-bit residuals; the decoded signal is kept |
| `add(name, d, f0, loop, env)` | Normalize to 0.9 peak, BRR, store with the pitch `f0` it plays at rate 1, the loop flag and the envelope (defaults: attack 0.002 s, decay 0, sustain 1, sustain rate 0, release 0.03 s) |

JavaScript's `Math.round` rounds halves up; the tool does the same (numpy rounds halves to even).

### 2.2 The 27 instruments

Looped samples use whole-number Hz over a whole or quarter second, so the loop is seamless. `rnd` is a random
starting phase. Envelope values are attack, decay, sustain, release in seconds; unlisted ones are the defaults.

| # | Name | Built from | f0 | Loop | Envelope |
|---|---|---|---|---|---|
| 1-3 | `sq12`, `sq25`, `sq50` | 0.25 s pulse wave, duty 0.125 / 0.25 / 0.5, 15 harmonics, 440 Hz | 440 | yes | default |
| 4 | `saw` | 0.25 s saw, 15 harmonics | 440 | yes | default |
| 5 | `sine` | 0.25 s sine | 440 | yes | default |
| 6 | `noise` | 0.5 s white noise | 1000 | yes | a 0.001, r 0.02 |
| 7 | `lead` | 1 s: saw (14 harmonics) x 0.6 plus odd harmonics x 0.4; two voices at 440 and 442 (0.55, 0.45; second at `rnd`), 0.4% vibrato; low-pass 4500 q 0.7, looped | 440 | yes | a 0.01, d 0.4, s 0.75, r 0.1 |
| 8 | `brass` | 1 s: saw 28 at 220 and 221 (`rnd`), low-pass 2400 q 0.8 | 220 | yes | a 0.06, d 0.4, s 0.7, r 0.15 |
| 9 | `strings` | 1 s: seven saws (30 harmonics, roll 1.1) at 217 to 223 Hz, each 1/7 at `rnd`; low-pass 3200, high-pass 160 | 220 | yes | a 0.3, r 0.5 |
| 10 | `choir` | 1 s: 30 harmonics weighted by three formants (750, 1150, 2800 Hz), three voices 219/220/221 at `rnd`, 0.6% vibrato | 220 | yes | a 0.35, r 0.5 |
| 11 | `hoover` | 1 s: saw 40 at 110 (0.35) and 108 (0.3, `rnd`), pulse 0.3 at 112 (0.3, `rnd`), sine 55 (0.35); low-pass 3200 q 0.9 | 110 | yes | a 0.01, d 0.5, s 0.8, r 0.2 |
| 12 | `reese` | 1 s: saw 40 at 110 and 111 (`rnd`); low-pass 1400 q 0.9 | 110 | yes | a 0.004, d 0.25, s 0.8, r 0.05 |
| 13 | `sub` | 0.5 s: harmonics 1, 0.25, 0.1 at 110 | 110 | yes | a 0.005, r 0.06 |
| 14 | `organ` | 0.5 s: drawbar harmonics 1, .8, .6, .5, 0, .3, 0, .25, 0, .1 at 220 | 220 | yes | a 0.002, d 0.2, s 0.35, r 0.06 |
| 15 | `piano` | 2 s: 16 stretched partials of 262 Hz, two strings 0.7 Hz apart, each decaying faster the higher; a 30 ms band-passed noise knock | 262 | no | r 0.2 |
| 16 | `epiano` | 2 s FM: index 1.6 falling to 0.25, plus a 14th-harmonic tine ping | 262 | no | r 0.25 |
| 17 | `bell` | 2 s FM at ratio 3.5, index 2.2 falling | 523 | no | r 0.5 |
| 18 | `orch` | 0.9 s: seven saws on root, fifth and octaves of 131 (`rnd`), a fast-decay shape, band-passed noise scrape, a 65.5 Hz thump; low-pass 5000 | 131 | no | r 0.3 |
| 19 | `timp` | 2 s: five drum-head modes of 87 Hz that sag 2% after the strike; low-passed noise thud | 87 | no | r 0.5 |
| 20 | `kick` | 0.4 s: 45 Hz partial dropping from 3.6x, noise click, `tanh(1.6x)` | 440 | no | default |
| 21 | `snare` | 0.3 s: 185 and 330 Hz partials, high-passed noise, `tanh(1.4x)` | 440 | no | default |
| 22 | `hat` | 0.1 s noise, high-pass 7000, decay 18 ms | 440 | no | default |
| 23 | `ohat` | 0.45 s noise, high-pass 6500, decay 130 ms | 440 | no | default |
| 24 | `crash` | 1.5 s noise, high-pass 3500, decay 0.55 s; partials 3120, 4200, 5470 | 440 | no | default |
| 25 | `ride` | 1 s noise, high-pass 6000; partials 2520, 3470, 5200 | 440 | no | default |
| 26 | `clap` | 0.3 s band-passed noise: three 10 ms bursts, then a tail | 440 | no | default |
| 27 | `boom` | 1.8 s brown noise with random crackle, low-pass 1500, decay 0.5 s | 440 | no | default |

The exact numbers are in `tools/audio/instruments.py`, which follows `buildSamples()` line by line and in the
same order, so it draws random numbers in the same order as the browser does.

### 2.3 A voice

`voice(name, hz, dur, options)` keys one sample on and off.

*   **Pitch** is the playback rate `hz / f0`.
    *   `bend` (semitones) starts the rate that far off and glides to pitch over `bendT` (default 0.08 s),
        exponentially.
    *   `slide` (Hz) glides exponentially to that pitch by the end of `dur`; with a bend, the slide starts
        when the bend ends.
    *   `vib` adds a 5.5 Hz sine of depth `rate x vib` to the rate, starting 0.12 s into the note.
*   **Envelope** (`a`, `d`, `s`, `sr`, `r`, the instrument's unless overridden): a straight rise to the
    volume over `min(a, dur / 2)`; then, if `d`, an exponential approach to `volume x s` with time constant
    `d`; then, if `sr`, from `3 d` after the attack a fade to nothing with time constant `sr`; at key-off
    (`dur`) a straight fall to nothing over `r`.
*   **Swell** replaces the envelope: a straight rise from nothing to the volume over the whole note, then a
    30 ms fall.
*   A looped sample wraps; a one-shot sample ends when it runs out.
*   `pan` (-1 to 1, equal power), `echo` (how much is sent to the echo), `delay` (seconds before key-on).

### 2.4 Mixing, the echo and the output chain

```text
 effect voice ─ pan ─┬─ x 0.7 ─────────────────────────────┐
                     └─ x echo send ──────────┐            │
 song voice ─ track volume ─ track pan ─┬─ x 0.5 ──────────┼─► low-pass 12 kHz ─► compressor ─► x 0.6 ─► out
                                        └─ x send x 0.5 ─┐ │            ▲
                                                         ▼ ▼            │
                                   echo: delay ─► low-pass ─┬─ x mix ───┘
                                           ▲                │
                                           └─── x feedback ─┘
```

*   **Echo.** One stereo delay line whose output passes a low-pass and feeds back. Settings: `delay`
    (seconds, at most 0.24), `fb`, `mix`, `tone` (Hz). The default is 0.128, 0.3, 0.3, 3500. Each song sets
    its own when it starts: 0.144, 0.5, 0.4, 3000 for title, base and the jingles that follow them; 0.144,
    0.35, 0.3, 3000 for missions; 0.128, 0.35, 0.3, 3500 for the boss song and the victory jingle. Sound
    effects go through whatever the current song set.
*   **Output filter.** A low-pass at 12 kHz, standing in for the SNES's soft top end.
*   **Compressor.** The browser's own, threshold -12 dB, ratio 4, the rest at the browser's defaults (knee
    30 dB, attack 3 ms, release 250 ms). See 2.5.
*   **Master volume** 0.6.
*   A chord's notes are each played at `1 / sqrt(notes)` so a chord is not louder per note.

### 2.5 What the browser added, and what stands in for it

| Browser behaviour | In the tool |
|---|---|
| Samples are at 32 kHz; the browser plays them at the sound card's rate with straight-line interpolation | The tool renders at 48 kHz (this PC's rate) with the same interpolation |
| The playback rate changes in steps of 128 output samples, not smoothly. Until a note's first step boundary the rate is 1, and a glide (bend or slide) begins at that boundary, not at key-on, while still ending on time | The same, measured in Chrome with a sample that reads back its own position |
| A note may start between two output samples | The same |
| The echo's feedback arrives one 128-sample block late, so repeats are 2.7 ms further apart than the delay | The same |
| Filters built from the browser's low-pass node take their `Q` in decibels (the echo's is 1 dB, the output's 0.5 dB) | The same formula |
| The compressor is Chrome's: a soft knee starting at the threshold, a release that adapts, a 6 ms look-ahead, and a fixed make-up gain (+0.4 dB at these settings). With its 30 dB knee it is gentle: a full-level tone is turned down about half a decibel | A port of that algorithm; the 6 ms delay is taken back out so an effect starts on its first sample |
| Sound effects and music share the compressor, so a loud effect ducks the music, by a fraction of a decibel | Not reproduced: files are rendered one at a time and Godot mixes them. Levels are kept as the chain gives them, with no per-file normalizing, so the balance between effects and music is the browser's |
| `Math.random` (sample phases, noise, the `beam` effect's pitch) | One seeded source (2.6) |

### 2.6 Random numbers

The tool has its own xorshift32 source (the same algorithm as the play source, a different object), seed
1992, for the bank. The bank is always built whole and in order, so a render repeats. An effect with a random
pitch is rendered as several numbered variants from a seed made from its name.

### 2.7 The sequencer

*   A track's notes are tokens `NAME:LEN`, `LEN` in steps (sixteenths); a step is `15 / bpm` seconds.
*   `R` is a rest. `A4+C5+E5:2` is a chord. `orch@F#3:4` plays one token on another instrument; it keeps the
    track's bend and vibrato (so the orchestra hits on the hoover track glide up an octave, as they do now).
*   A note sounds for its length times the track's `gate` (default 0.92).
*   **Drum tracks** (`inst` is `kit`) use letters, each a whole sample at a fixed volume, rate and pan:

| Letter | Sample | Volume | Rate | Pan |
|---|---|---|---|---|
| `K` | kick | 1 | 1 | 0 |
| `S` | snare | 0.8 | 1 | 0 |
| `G` (ghost snare) | snare | 0.28 | 1.06 | 0 |
| `H` | hat | 0.3 | 1 | 0.3 |
| `O` | ohat | 0.3 | 1 | 0.3 |
| `C` | crash | 0.5 | 1 | -0.35 |
| `Y` | ride | 0.3 | 1 | 0.35 |
| `P` | clap | 0.5 | 1 | -0.15 |
| `Z` (riser) | noise sliding 300 to 3000 Hz, swelling over its length | 0.35 | | 0 |

*   A looping song starts every track again from its first note when the track ends. One-shot songs stop.

## 3. What in the design's starting notes the code proves wrong

| The note | What the code shows |
|---|---|
| "short one-shot songs for clear and fail" | There are three: `stage` (the start fanfare, also played for an ordinary clear), `victory` (a boss beaten, or a perfect clear) and `gameover` |
| "three shot sounds shared by all guns" | Four are used by the guns: `shoot`, `spread`, `missile` and `charge`. The laser plays `spread`. `beam` is the enemy's silencing beam, not a gun |
| The output chain is "the output filter and what stands in for the browser's compressor" | True. Measured, the compressor does little at these settings: a fixed +0.4 dB and about half a decibel off the loudest moments. It is ported anyway, so levels match |
| The instruments are "samples played like the S-DSP" (the file's own header) | The browser interpolates in straight lines and steps the pitch every 128 samples; there is no Gaussian filter, only a 12 kHz low-pass. The tool follows the code, not the header |
| "through the same echo" | The browser's echo is not quite the one the code asks for: its repeats come one block (2.7 ms) late. Found by measurement, and copied |
| "the echo and its settings per song" | True; and effects have no echo of their own. They use the current song's, so an effect's file has one echo baked in (section 4.2) |
| The envelope | It has a fifth value, a sustain rate, that no instrument uses. The tool supports it |
| Song data is "the flattened form `arrange` produces" | True, and simpler than expected: after `arrange` a track is its options and one string of tokens. The page itself can write that out, so no song is retyped |
| (not in the notes) | The browser refuses to start the same effect twice within 30 ms. That is a rule for the game's sound player in Phase D, not for this tool |

None of these changes the goal, the exit check or the technical plan.

## 4. Data formats

### 4.1 A song: `data/audio/songs/<id>.json`

```json
{
  "version": 1,
  "id": "fixed_short",
  "title": "A fixed short song",
  "bpm": 104,
  "loop": true,
  "echo": { "delay": 0.144, "fb": 0.35, "mix": 0.3, "tone": 3000 },
  "tracks": [
    { "inst": "kit", "vol": 0.9,
      "notes": ["K+H:1 R:1 H:1 R:1 S+H:1 R:1 H:1 G:1 K+H:1 R:1 H:1 R:1 S+H:1 R:1 O:1 R:1",
                "K+C:1 R:1 H:1 R:1 S+H:1 R:1 H:1 R:1 Z:4 S:1 S:1 S:1 S:1"] },
    { "inst": "sub", "vol": 0.5, "notes": ["D2:12 D3:4", "C#2:12 C#3:4"] },
    { "inst": "piano", "vol": 0.28, "pan": 0.3, "echo": 0.3,
      "notes": ["R:1 D5:1 R:1 A5:1 R:1 F#5:1 R:1 A5:1 D4+F#4+A4:4 R:4", "epiano@C#5:2 epiano@F5:2 R:12"] },
    { "inst": "hoover", "vol": 0.24, "bend": -12, "bend_t": 0.12, "echo": 0.2,
      "notes": ["orch@D3:4 R:12", "C#3:8 R:8"] },
    { "inst": "lead", "vol": 0.24, "echo": 0.35, "vib": 0.006, "gate": 0.92,
      "notes": ["A5:3 F#5:1 A5:4 D6:8", "G#5:6 F5:2 C#5:8"] }
  ]
}
```

| Field | Meaning | Default |
|---|---|---|
| `version` | 1 | required |
| `id` | The file's name without `.json` | required |
| `title` | For pages | the id |
| `bpm` or `step` | Tempo: a step is `15 / bpm` seconds, or `step` seconds. Exactly one of the two | required |
| `loop` | `true`: rendered as one seamless loop. `false`: plays once with its tail | required |
| `echo` | `delay` (0.016 to 0.24 s), `fb` (0 to 0.9), `mix` (0 to 1), `tone` (Hz) | 0.128, 0.3, 0.3, 3500 |
| `tracks[].inst` | An instrument name, or `kit` | required |
| `tracks[].vol` | Track volume | 0.3 |
| `tracks[].pan` | -1 (left) to 1 | 0 |
| `tracks[].echo` | Echo send | 0 |
| `tracks[].gate` | Part of each note's length that sounds | 0.92 |
| `tracks[].bend`, `bend_t` | Glide into each note from this many semitones away, over this many seconds | none, 0.08 |
| `tracks[].vib` | Vibrato depth, as a part of the pitch | 0 |
| `tracks[].notes` | A list of token strings, joined with spaces. One string a bar by convention | required |

Rules the loader checks, each reported as a sentence: every instrument exists; every token parses; note names
are `C0` to `B8` with sharps only; kit letters appear only on a kit track and are known; lengths are whole
numbers of at least 1; in a looping song every track has the same total length.

A looping song is rendered as the browser plays it from the second pass on: whatever is still sounding at
the end (releases, drum tails, the echo) carries into the start, and the file's last sample leads into its
first.

### 4.2 Sound effects: `data/audio/sfx.json`

```json
{
  "version": 1,
  "echo": { "delay": 0.144, "fb": 0.35, "mix": 0.3, "tone": 3000 },
  "sfx": {
    "shoot": { "voices": [ { "inst": "sq12", "hz": 1800, "dur": 0.07, "slide": 520, "vol": 0.3 } ] },
    "die": { "voices": [
      { "inst": "boom", "hz": 300, "dur": 1.8, "slide": 150, "vol": 1, "echo": 0.5 },
      { "inst": "lead", "hz": 660, "dur": 0.14, "delay": 0.0, "vol": 0.35, "echo": 0.5 },
      { "inst": "lead", "hz": 520, "dur": 0.14, "delay": 0.1, "vol": 0.35, "echo": 0.5 } ] },
    "beam": { "variants": 4,
      "voices": [ { "inst": "saw", "hz": [420, 620], "dur": 0.12, "slide": 900, "vol": 0.2, "vib": 0.03 } ] }
  }
}
```

| Field | Meaning | Default |
|---|---|---|
| `echo` | The one echo every effect is rendered through: the mission song's, which is what effects were heard through in play | required |
| `sfx.<name>.voices[]` | The voices, all keyed at once unless delayed | required |
| `inst`, `hz`, `dur` | Instrument, pitch in Hz, seconds held | required |
| `hz` as `[low, high]` | A random pitch in that range, one draw per variant | |
| `vol`, `pan`, `echo`, `delay` | Volume, pan, echo send, seconds before key-on | 1, 0, 0, 0 |
| `slide`, `bend`, `bend_t`, `vib`, `swell` | As in 2.3 | none |
| `env` | Envelope values to override: `a`, `d`, `s`, `sr`, `r` | the instrument's |
| `variants` | How many numbered files to make (`beam_1` ...) when a pitch is random | 1 |

An effect's file ends when it has fallen 70 dB below full level and stays there. It is mono when both sides
are the same.

The file starts with the browser game's 26 effects, copied value for value.

### 4.3 Rendered files

| What | Format | Where |
|---|---|---|
| A song for the game | Ogg Vorbis, 48 kHz, stereo | `tools/out/audio/` until chosen; `assets/audio/music/<id>.ogg` when installed |
| A long take on a page | MP3 (every browser plays it; Safari does not play Ogg) | inside the page only |
| An effect | WAV, 48 kHz, 16-bit | `tools/out/audio/` until chosen; `assets/audio/sfx/<name>.wav` when installed |
| The bank, cached | `tools/out/audio/bank_<hash of the code>.npz` | never in git |

An installed looping song has `loop=true` in its Godot import file.

### 4.4 The audio page description: `tools/review/build_audio_page.py`

```json
{
  "title": "The sound tool: first listen",
  "intro": "...",
  "cards": [
    { "id": "S1", "heading": "Fighter shot", "text": "...",
      "takes": [ { "sfx": "shoot", "caption": "The new tool" },
                 { "legacy": "sfx/shoot.wav", "caption": "The browser game" } ],
      "choices": ["Sounds the same", "Different (say how)"] },
    { "id": "M1", "heading": "Mission song", "text": "...",
      "takes": [ { "song": "data/audio/songs/x.json", "seconds": 75 } ],
      "choices": ["Pick", "Not this one"] }
  ]
}
```

A take is one of `sfx` (a name in `sfx.json`), `song` (a song file, rendered and encoded) or `legacy` (a file
under `tools/out/audio/legacy/`, made by the capture tool). The tool renders each, writes an ordinary page
description beside the files and calls `build_page.py`. Other card fields pass through.

## 5. The browser game's own sound, captured

`tools/audio/legacy_capture.py` serves a small page and `legacy/js/audio.js` (unchanged, read only) to
headless Chrome or Edge. The page swaps the live sound output for an offline one, so the engine renders
straight into a buffer with no speakers or microphone involved, and posts the result back as WAV files under
`tools/out/audio/legacy/`. It also replaces `Math.random` with the tool's seeded source, and writes out:

*   every effect and every song (songs: one pass from a cold start);
*   the 27 decoded instrument samples;
*   the seven songs as data, which become `test/tools/fixtures/audio/legacy_songs.json` (`--fixture`).

It can also play a new song file through the old engine, which is how the tool's handling of bends, slides and
the drum kit was checked one feature at a time.

`--compare` then renders the same things with the tool and prints, for each, how closely the two match
(level difference in dB, and correlation). That is the objective check behind the first page; the owner's ear
is the real one.

**Result, 2026-12-03.** All 27 instruments match at 1.0000 (correlation) and 0.00 dB. The 25 effects with a
fixed pitch match at 1.0000 and 0.00 dB. The seven songs, one pass each, match at 0.9989 to 1.0000 and 0.00 dB.

## 6. Which sounds the first stages need

The first stages are Phase D's fixture, the ship of Phase E and the top-down and side-view stages of F and G.
"Legacy" is the browser game's effect the sound starts from; the owner chooses each on the effects page.

| Sound | Starts from | Note |
|---|---|---|
| Fighter twin cannon | `shoot` | |
| Guardian spread shot | `spread` | |
| Battloid laser | new | The browser game reused `spread`; a sound of its own is offered (idea F58) |
| Second gun of each form | new, in Phase E | The guns are not chosen yet; their sounds go on the Phase E page |
| A shot hits an enemy | `hit` | |
| A shot bounces off a protected part | `tink` | |
| A boss part is hit | `bossHit` | |
| An enemy is destroyed | `explode` | |
| A heavy or a boss part is destroyed; the boss dies | `boom` | |
| The ship is hit and loses a shield | `armor` | |
| The ship is destroyed | `die` | |
| Form change | `transform` | |
| The special (a bomb) | new | The browser game's MEGA CRUSH played `boom`; offered: a charge into a blast |
| No special left | `denied` | |
| An enemy starts its attack run | `dive` | |
| Near miss | `whoosh` | If idea F14 is taken in Phase F |
| Menu: move, choose, refused | `move`, `select`, `denied` | For the stage list and pause |
| Stage start | song `stage` | One-shot |
| Stage clear | song `victory` | One-shot |
| Mission failed | song `gameover` | One-shot |

Not needed until later phases: `missile`, `charge`, `beam`, `silence`, `restore`, `oneup`, `blip`,
`takeoff`, `land`, `cash`, `levelup`. They stay in `sfx.json` so they can be heard, and are installed when a
phase needs them.

The exit check asks for one song each for the top-down and side-view stages. A boss song is not in it; if
the owner wants the simple bosses to have their own, that is one more page in Phase F.

## 7. Files

| File | Action | What |
|---|---|---|
| `tools/audio/instruments.py` | Create | The seeded source, the helpers of 2.1, BRR, the 27 instruments, the cached bank |
| `tools/audio/engine.py` | Create | The voice, envelope, pan, echo, filters, compressor and chain of 2.3 to 2.5 |
| `tools/audio/render.py` | Create | Loads and checks the two data formats; renders a song or an effect; writes WAV and Ogg. `python tools/audio/render.py song <file> [--once]`, `sfx <name>`, `sfx --all`, `check` |
| `tools/audio/legacy_capture.py` | Create | Section 5 |
| `tools/audio/install.py` | Create (step 5) | Renders a chosen song or effect into `assets/audio/`, marks it approved in the registry, sets the loop flag |
| `tools/review/build_audio_page.py` | Create | Section 4.4 |
| `data/audio/sfx.json` | Create | The 26 effects; new ones as they are made |
| `data/audio/songs/` | Create | Song takes; the chosen songs stay, rejected takes are deleted once the choice is recorded |
| `.claude/skills/acen-songs/SKILL.md` | Create (step 4) | How to write an Acen-derived song as a song file and bring takes to the owner |
| `assets/audio/music/`, `assets/audio/sfx/` | Create (step 5) | Only what the owner chooses |
| `test/tools/fixtures/audio/fixed_short.json` | Create | The fixed short song of the exit check; it uses every feature of the format |
| `test/tools/fixtures/audio/legacy_songs.json` | Create | The browser game's seven songs as data, written by the capture tool |
| `test/tools/test_audio_instruments.py` | Create | Section 8 |
| `test/tools/test_audio_engine.py` | Create | |
| `test/tools/test_audio_render.py` | Create | |
| `test/tools/test_audio_data.py` | Create | |
| `test/tools/test_audio_tools.py` | Create | |
| `test/unit/test_audio_assets.gd` | Create (step 5) | Every registered sound loads in Godot; looping songs loop |
| `README.md`, `CLAUDE.md`, `docs/tech-design.md`, `docs/process.md`, `CHANGELOG.md`, `docs/roadmap.md`, `docs/decisions.md`, `data/art/registry.json` | Modify | Kept current |

The design's "likely files" named `tools/review/build_songs.py` and one `test_render.py`; the page tool
serves effects as well as songs, and the tests are split by module.

## 8. Tests

All in `test/tools/` (Python `unittest`), run by `python tools/test_fast.py --changed` after any change under
`tools/` or `data/`.

| Test | Proves |
|---|---|
| The seeded source gives 270369, 67634689, 2647435461 from seed 1 | The source is the documented one |
| `len`, `cycle`, `saw`, `pulse` against hand-worked values; rounding of halves | The helpers match the browser's arithmetic |
| BRR: silence stays silence; a sine comes back within the format's error; the output stays in 16 bits | The encoder |
| The bank has the 27 names with the documented f0, loop flag, length and envelope; every sample peaks below 1 | The table in 2.2 |
| A looped instrument's end leads into its start (no jump larger than its largest step) | Seamless loops |
| The first instruments built twice give the same samples | The bank repeats |
| Envelope values at hand-worked times, with and without decay, sustain rate and swell | 2.3 |
| A voice with a slide lands on the target pitch; a bend starts off pitch and arrives; pitch moves in steps of 128; read positions equal the ones measured in Chrome for a note on a block boundary, between samples, and gliding | 2.3, 2.5 |
| Pan: equal power, and a centered unpanned voice is equal on both sides | 2.4 |
| Echo: an impulse returns after exactly the delay, scaled by the mix, and again one block later than twice the delay, scaled by the feedback | 2.4, 2.5 |
| Compressor: quiet input gets only the fixed gain; loud input is reduced; the output is not delayed | 2.5 |
| Token parsing: rests, chords, borrowed instruments, kit letters, bad tokens reported | 2.7 |
| Every rule of 4.1 and 4.2 rejects a bad file with a sentence | The loader |
| `data/audio/sfx.json` and every file in `data/audio/songs/` pass the loader | The data |
| The browser game's seven songs (the fixture) pass the loader | The format holds everything the old songs use |
| **The fixed short song, rendered in two separate processes with the bank cache off, gives the same samples** | The exit check |
| The fixed short song as a loop: the last sample leads into the first; its length is the song's | Seamless song loops |
| An effect starts on its first sample and ends in silence; a random-pitch effect's variants differ and repeat | 4.2 |
| WAV writing round-trips; the page tool turns a description with each kind of take into a page | The tools |
| (Godot, step 5) Every sound in the registry loads; installed looping songs have their loop flag | The installed files |

## 9. Order of work

1.  This plan.
2.  The tool and its tests; the capture; the comparison numbers.
3.  The first page: five effects and the mission song, each beside the browser game's capture. Wait for the
    owner.
4.  The Acen skill; pages of song takes and of the effects in section 6.
5.  Install what he chooses; registry; decisions; the exit check.

## 10. After the first page (2026-12-03)

The owner judged every effect and the song to sound the same as the browser game, and the loop's join clean.
He did not accept the music: "The quality of that music is not good enough", and directed that the skill learn
from reference songs on his PC, two and later three more (`docs/decisions.md`). This changes one sentence of the design's section 13
for music: the tool's target for songs is no longer the browser game's songs but better ones. It is his change,
made by him. The tool, the formats and the exit check stand.

What was added in answer:

*   `docs/research/acen-study.md`: the five songs measured bar by bar.
*   A second group of instruments (section 2.2 lists the first): `subdeep` (a driven sine sub, looped),
    `bassroll` (a saw and square whose filter snaps shut, one-shot), `stabmaj` and `stabmin` (a sampled chord of
    detuned saws), `pianobright`, and the break kit `kit2`: `bkick`, `bsnare`, `bhat`, `bohat`, `tom`.
*   The break kit's letters (`"inst": "kit2"`): `K` bkick, `S` bsnare, `G` ghost bsnare (0.3, rate 1.05), `H`
    bhat, `O` bohat, `C` crash, `Y` ride, `P` clap, `T` tom, `L` low tom (rate 0.75), `Z` riser.
*   Song format additions, all optional:

| Field | Meaning | Default |
|---|---|---|
| A token's third field, `NAME:LEN:LOUD` | The note's loudness as a percent of its usual volume, 1 to 200 | 100 |
| `swing` (song) | Every second step is played this much of a step late, 0 to 0.5 | 0 |
| `tracks[].drive` | Soft saturation of the track's own bus before its volume, pan and echo send, above 0 to 10 | none |

*   Arrangements: `tools/audio/arrangements/<id>.py` and `tools/audio/compose.py` (its header has the
    vocabulary). `python tools/audio/compose.py --all` writes every song file; `--check` and a test fail if a song
    file is not what its arrangement gives.
*   The skill, `.claude/skills/acen-songs/SKILL.md`.
*   Tests: `test/tools/test_audio_compose.py`; loudness, swing, drive and the second group in the existing files;
    every stage song renders with a peak between 0.4 and 0.8.

## 11. After the page of new takes (2026-12-03)

The owner turned the sound of all three takes down (`docs/decisions.md`): distorted bass and kick, poor thin
drums, an unacceptable melody instrument; he approves instruments himself; the music is not to have the old
game's sound quality. Section 10's second group of instruments and `drive` remain in the tool but are not used
for new songs. Added in answer:

*   `tools/audio/hifi.py`, the clean instruments, at 48 kHz with no BRR: recordings of real drums, pianos,
    vibraphone and glockenspiel from VCSL (public domain, CC0; downloaded once to `tools/out/vcsl/`) and
    undistorted synth subs, basses, leads, pads and stabs. An instrument is a list of zones by pitch. Twelve
    kits `kit_<kick>_<snare>` share one set of letters: `K S G H h O C Y P T L` and `M` tambourine, `A` shaker,
    `N` conga, `B` cowbell.
*   Song format additions:

| Field | Meaning | Default |
|---|---|---|
| `chain` (song) | `legacy`: the browser game's low-pass, compressor and master. `clean`: echo, hall reverb and a master volume only; if the result would clip, the whole song is turned down | `legacy` |
| `tracks[].verb` | How much of the track goes to the hall reverb (clean chain), 0 to 1 | 0 |
| `tracks[].duck` | How far the track is pushed down as each kick (`K` on any kit track) lands, 0 to 1; it recovers in about a tenth of a second | 0 |

*   The page tool takes a whole song inside a description (`song_data`) and can set a clip's peak (`normalize`),
    for instrument auditions.
*   Tests: `test/tools/test_audio_hifi.py`.
*   The page "Chimera Wing music: choose the instruments". Songs wait on his picks.

Still to build, in his words a "skill or set of skills" that can "create a new song on the spot" and make
"down-tempo, ambient, progressive, and drum and bass versions of any song idea": after the instruments.

## 12. After the instrument page (2026-12-03)

He approved two kicks, three snares, the round sub, three moving basses, six melody instruments and three for
chords, and said of the layered clip "This is the quality I want" (`docs/decisions.md` has his words and the
list). Section 11's last paragraph is now built:

*   `hifi.APPROVED` and `hifi.WAITING` (four percussion sounds he has not heard). `compose.py` refuses a song
    that uses anything not approved. `python tools/audio/hifi.py --keep` keeps the approved recordings in
    `tools/audio/samples/` (3.3 MB), so renders and tests need no network.
*   `tools/audio/styles.py`: `Idea` (home, minor, bpm, chords, turn, motif, answer, bass, riff, beat, sounds;
    `Idea.problems()` gives its rules) and five styles, each a function from an idea to a song:

| Style | Tempo | Bars | What it is |
|---|---|---|---|
| `breakbeat` | the idea's, 104 to 121 | 64 | The main style: opening, break, the rolling sub, bass and drums alone, breakdown, return |
| `downtempo` | 0.8 of it, 84 to 96, swung | 56 | A lazy break, vibes, warm pad, soft square bass |
| `ambient` | 0.66 of it, 68 to 80 | 40 | No drums; pads, held sub, the tune at half speed |
| `progressive` | 122 to 126 | 72 | A kick on every beat, long builds, a 16-bar breakdown |
| `dnb` | 172 | 96 | A two-step break, the tune at half speed |

*   An arrangement file is now an idea and `songs()`; `versions(IDEA)` gives the song and its four versions as
    `<id>.json` and `<id>_<style>.json`. `compose.py` gained `parts`, `join`, `shift`, `stretch`, `thin`,
    `echo_at`, and three more bass letters in `roll` (`T` minor third, `F` fifth, `S` flat seventh).
*   `tools/audio/measure.py`: the numeric checks as a tool.
*   Two skills: `acen-songs` (write a new idea) and `song-versions` (versions, and how to add a style).
*   Takes B and C redone as ideas, take D written new; take B in all four other styles.
*   Four new effects in `data/audio/sfx.json` for the two sounds section 6 calls new: `laser`, `laserThin`,
    `bomb`, `bombFlat` (first-bank instruments, like the other effects).
*   Tests: `test/tools/test_audio_styles.py`; approvals and kept recordings in `test_audio_hifi.py`; the new
    vocabulary in `test_audio_compose.py`.
*   Pages with him: "Chimera Wing music: three songs and four versions" (https://claude.ai/artifact/Gt6NyD6cZWfGzDGrtnP8GQ) and "Chimera Wing: the sound
    effects the first stages need" (https://claude.ai/artifact/1ud593hGrc3txjumQLDjz6).

One correction to section 6: it says the owner chooses each effect "on the effects page" from the browser
game's effect. The effects page now also asks, per effect, whether it should be remade cleaner, since the
music left the old game's sound behind and the effects have not.

## 13. After the first songs page (2026-12-03)

No song was chosen; the effects were (`docs/decisions.md` has both, in his words). Changed in answer:

*   Song format: a kit track's `pitch`, semitones from -12 to 12, plays its drums slower and lower.
*   `styles.py`: every style with drums starts on its beat, says the tune simply first, brings chords later, has
    a bridge without drums, and gives each drum track one job. Fills, rolls and ghost notes are gone, and an
    idea's `beat` is a kick lane and a snare lane. `dnb` is at 160 BPM. A sixth style, `trance`, at 128 BPM.
    `ambient` is unchanged ("This style works").
*   On trial (`hifi.WAITING`): `snare_edm`, `clap_edm`, `hh_edm`, `hh_edm_open` (kit letters `E` closed hat, `U`
    open hat, `Q` clap; kits `kit_<kick>_edm`), `sweep_saw`, `sweep_soft`, `pluck_saw`.
*   Out of the approved list: `piano_fm`. Out of the kept recordings: the four percussion sounds he turned down.
*   Effects: `laser` and `bomb` chosen (the bomb is the take that was called `bombFlat`); every other first-stage
    effect kept as the browser game's. Section 6's table is settled but for the second guns (Phase E).
*   Page with him: "Chimera Wing music: darker drums, sweeping chords, six styles" (https://claude.ai/artifact/9QeAjkc3drs6jaLXeUdwjt).

## 14. After the second songs page (2026-12-03)

Still no song; take B "could work for the game" once the drums are fixed (`docs/decisions.md`). Changed in answer:

*   The break is pitched 3 semitones down. `hh_edm`, `hh_edm_open` and `sweep_soft` are approved; `snare_edm`,
    `clap_edm`, `sweep_saw` and `pluck_saw` are removed.
*   Five kits by The Last Shogunate's method, on trial: `kit_boom`, `kit_dust`, `kit_house`, `kit_techno`,
    `kit_dnb` (letters `K S H O A`). Breakbeat songs name `kit_boom` or `kit_dust`; progressive and trance use
    `kit_house`, drum and bass `kit_dnb`.
*   A seventh style, `techno`, 130 BPM, from measurements of his reference folders.
*   Takes C and D deleted; takes E (E minor, 112) and F (C minor, 106) written.
*   Page with him: "Chimera Wing music: the Shogunate drum kits, Techno, new songs" (https://claude.ai/artifact/WCkHtW8jhPYB9yM4DmcynH).

## 15. After the third songs page (2026-12-03)

The songs are close ("perfect except the snare", "very good. It just needs mixing"); he does the mix himself
from now on (`docs/decisions.md`). Changed in answer:

*   The mixing page: `tools/review/build_mix_page.py`, `render.render_stems`, a track's `name`, an idea's `mix`.
*   Song format: `tracks[].name`, small letters, digits and underscores; what a mixing page calls the track.
*   Instruments: the break kit approved (`kick_dnb`, `snare_dnb`, `hat_dnb`) and the house and metallic hats;
    the other Shogunate-method kicks, snares and claps removed. On trial: `snare_snip`, `snare_click`, `air`,
    `choir_ah`. Kit letters added: `D` the break kit's hat, `J j` the house hat closed and open, `I i` the
    metallic hat closed and open.
*   Styles: four bars of kick and bass to open and one to end (`Arrangement.only`); two drum rhythms in
    `breakbeat` and `dnb`; no snare in `techno`; the piano trick (`Idea.trick`) with a change of key in
    `breakbeat`; an idea's melody instrument carries its tune in every style.
*   The vault: five ideas (takes B, E, F, G, H), each in all seven styles: 35 songs, on five mixing pages.
    The phase's exit check still asks for one song each for the top-down and side-view stages; the rest stay in
    `data/audio/songs/` as the vault he asked for, to pull from in later phases.
