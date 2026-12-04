"""Take J: D major at 116 BPM, the first song in a major key. A tune on vibraphone that climbs to the same top
note over D Bm G A; the answer is on the grand piano and the bridge turns minor. Uses the piano trick, so with
the answer it has two pianos. Written after the owner asked for more pianos and fewer bells (2026-12-03)."""
from styles import *

IDEA = Idea(
    id="take_j", title="Take J", home="D", minor=False, bpm=116,
    chords=("D", "Bm", "G", "A"), turn=("Bm", "F#m", "G", "A"),
    motif=("F#5:3 A5:3 D6:2 A5:4 F#5:4", "F#5:3 B5:3 D6:2 B5:4 F#5:4",
           "G5:3 B5:3 D6:2 B5:4 G5:4", "E5:3 A5:3 C#6:2 A5:8"),
    answer=("D5:2 F#5:2 A5:4 F#5:2 D5:2 A4:4", "D5:2 F#5:2 B5:4 F#5:2 D5:2 B4:4",
            "D5:2 G5:2 B5:4 G5:2 D5:2 B4:4", "C#5:4 E5:4 A5:8"),
    bass=("LLLHLLLFLLLHLLFH", "LLHLLFLLLHLLFLHL"),
    riff=".x..x..x..x...x.",
    beat=(dict(K="x..x......x.....", S="....x.......x..."),
          dict(K="x..x......x..x..", S="....x.......x..x")),
    trick=True,
    sounds={"kick": "kick_deep", "snare": "snare_fat", "bass": "bass_square", "melody": "vibes", "answer": "grand", "figure": "glock"},
    # His mixes of 2026-12-03, as percent of the page times the level the page started from (styles.USUAL): both are candidates.
    mix={"ambient": {"tune": 0.35},
         "progressive": {"piano": 1.55, "air": 0.075, "figure_glock": 0.7, "tune": 0.315, "answer_piano": 1.8}})


def songs() -> list[dict]:
    return versions(IDEA, ["ambient", "progressive"])      # the other five: scrapped
