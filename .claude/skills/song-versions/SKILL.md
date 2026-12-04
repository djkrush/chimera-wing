---
name: song-versions
description: Make a down-tempo, ambient, progressive, trance, techno or drum and bass version of any Chimera Wing song idea, or add a new style of version. Use when asked for a version, remix, calmer or faster or darker mood of a song, music for a menu, briefing, hangar, map or ending made from a stage's song, or a new style.
---

# Versions of a song

Every song in the game is an idea (`Idea` in `tools/audio/styles.py`, written with the `acen-songs` skill)
played in a style. The same idea plays in any style, so a stage's song can come back calmer on its briefing
screen, faster in its boss fight, or with no drums over its ending, and still be that stage's song. Versions
are the owner's call like any song. A run of this skill ends the same way as `acen-songs`: on mixer pages
(`python tools/review/build_mix_page.py`), several songs each in every style, where he sets the levels and
marks each candidate, rework or scrap. His words go in `docs/decisions.md`, his levels in the idea's
`mix={"<style>": {...}}`, and nothing is installed before he picks.

## Making versions

In the idea's file `tools/audio/arrangements/<id>.py`:

```python
def songs() -> list[dict]:
    return versions(IDEA)                           # the idea in all seven styles
    # return versions(IDEA, ["breakbeat", "ambient", "dnb"])     # or only the styles named (what he scrapped is left out)
```

`python tools/audio/compose.py --all` writes `data/audio/songs/<id>.json` and `<id>_<style>.json`. Then
`python tools/audio/measure.py data/audio/songs/<id>_<style>.json` must print no PROBLEM line. Nothing about
the idea is rewritten by hand for a version; if a version needs a different tune, it is a different song.

## The styles and what each keeps

| Style | Tempo | Drums | The tune | The bass | For |
|---|---|---|---|---|---|
| `breakbeat` | the idea's, 104 to 121 | two rhythms on two kits: the idea's beat on the break kit, a second, very different and as loud, on a recorded kit; pitched 3 down; opens and ends on four bars of kick and full bass | on the idea's melody instrument | the idea's shape on the sub, doubled above | stages |
| `downtempo` | four fifths of it, 84 to 96, swung | a slow beat, real kick, deep snare, pitched down a little | vibes; thinned at first | long sub; the shape at half density on a soft square bass | briefings, the carrier, a calm stretch |
| `ambient` | two thirds of it, 68 to 80 | none: a soft shaker and hat in the middle | half speed on vibes, bells answering | one held sub note a bar | the map, story screens, an ending |
| `progressive` | 122 to 126 | the break kit's kick on every beat, a tight snip of a snare, the house hat between | first whole in the bridge on piano, then on the soft lead | sub between the kicks; the shape with the kick's steps left out | long flights, a boss approach |
| `trance` | 128 | the break kit's kick on every beat, a click of a snare, a drum-machine hat 9 semitones down | whole in the bridge on vibes, then on the soft lead | three notes after every kick, from the shape | a launch, a victory run, a wide-open stage |
| `techno` | 130 | a deep kick on every beat, no snare or clap, metallic hats | whole in the bridge, then on top; a repeating figure made of its notes runs through | a note on every sixteenth between the kicks | a fortress, a boss, machinery |
| `dnb` | 160 (80 at half time) | two rhythms on two kits: a two-step beat on the break kit, a second, very different and as loud, on a recorded kit; opens and ends on four bars of kick and full bass | half speed, so it is sung near the breakbeat song's pace | the shape at half density on the sub | bosses, escapes, a timed run |

His verdicts so far (`docs/decisions.md`, 2026-12-03): ambient "works"; progressive "works", "almost perfect";
down-tempo "works"; drum and bass was wrong at 172 and is now 160, and its drums "don't fit the style" on a
recorded kit; techno was his request, after Umek, Genix, Horisone, Stiv Hey, Joyhauser and Shadym and the Techno
folders under `G:\My Music\Matt 2022.*` (measure many tracks for a style's traits; copy none); trance was his request, after Above
and Beyond, Ilan Bluestone and the Anjunabeats artists (learn the genre's traits from them; copy nothing).

Every style with drums opens with four bars of kick and bass alone and ends with one. Two rhythms are only
for breakbeat and drum and bass: never where the kick is on every beat. With `trick=True` on the idea, every
style but ambient adds the piano trick (the tune walked, then in chords).

What every version keeps from the idea: its melody instrument, home note and chords (ambient and dnb hold each chord two bars), the
tune and its answer, the bass shape, the chord rhythm, and the breakdown's turn. What it changes: tempo, beat,
instruments, form. In ambient and dnb the tune is stretched to half speed (`compose.stretch`); where a style
wants fewer notes it thins the tune to the ones on the beat (`compose.thin`).

Two ideas never sound the same in one style: beats, fills and percussion patterns are chosen from each
style's small bank by the idea's id (`styles.pick`), always the same for the same idea.

## Adding a style

Write a function beside the others in `tools/audio/styles.py` and add it to `STYLES`. Model: `downtempo`.

1. Say what the style is in the function's first lines: tempo, bars, what arrives when.
2. `a = start(idea, "<name>", "<Title>", bpm, swing, level, echo_at(bpm))`, then sections of 8 or 16 bars
   whose chords come from `idea.chords` and `idea.turn` (`held(chords, 2)` when a chord lasts two bars).
3. One small function per track, from a `Bar` to its tokens. Use the idea through `line(idea.motif, b)`,
   `roll(low(b.chord), idea.bass[b.i % 2])`, `pat(idea.riff, voicing(b.chord))`, `idea.beat`; never write notes
   that ignore the idea.
4. The rules of `acen-songs` hold ("His verdicts" and "When the style itself must change"): approved
   instruments, the kick on bar one and a simple tune first, one job a drum track with no fills, a bridge
   without drums, chords on a sweep or pad, ducked undriven bass, a change every 8 bars (16 above 150 BPM), a
   loop that turns.
5. Set `level` so `measure.py` shows a peak of 0.6 to 0.9 and no PROBLEM line for at least two ideas.
6. Add the style to the table above and to the tempo test in `test/tools/test_audio_styles.py`; the other
   tests there cover every style in `STYLES` without change.
7. A new style is a new sound to him: bring it on a page before any song depends on it.

Nobody has heard a version before he does. Say so on the page.
