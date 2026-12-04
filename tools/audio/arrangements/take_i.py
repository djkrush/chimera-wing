"""Take I: G minor at 104 BPM, a piano song. The tune is on the grand piano, a figure that rises a fourth and
settles over Gm D# A# F; the repeating notes are a second piano and the answer is on vibraphone. A bass with
gaps. No piano trick. Written after the owner asked for more pianos and fewer bells (2026-12-03)."""
from styles import *

IDEA = Idea(
    id="take_i", title="Take I", home="G", minor=True, bpm=104,
    chords=("Gm", "D#", "A#", "F"), turn=("G", "D#", "A#", "D"),
    motif=("D5:2 G5:2 A#5:4 A5:2 G5:2 D5:4", "D#5:2 G5:2 A#5:4 G5:2 D#5:2 A#4:4",
           "D5:2 F5:2 A#5:4 A5:2 F5:2 D5:4", "C5:4 F5:4 A5:8"),
    answer=("G5:4 D5:2 A#4:2 D5:4 G5:4", "G5:4 D#5:2 A#4:2 D#5:4 G5:4",
            "F5:4 D5:2 A#4:2 D5:4 F5:4", "A5:6 G5:2 F5:8"),
    bass=("L..LH..LL.HL..LH", "L.HL..LHL..LH.L."),
    riff="x..x..x...x..x..",
    beat=(dict(K="x.....x..x......", S="....x.......x..."),
          dict(K="x.....x..x..x...", S="....x.......x...")),
    sounds={"kick": "kick_real", "snare": "snare_clap", "bass": "bass_fm", "melody": "grand", "answer": "vibes", "figure": "grand",
            "downtempo/melody": "grand", "ambient/melody": "grand"},
    # His mixes of 2026-12-03, as percent of the page times the level the page started from (styles.USUAL): all four are candidates.
    mix={"progressive": {"air": 0.15},
         "trance": {"shakes": 0.5, "air": 0.09, "mallets": 0.35, "answer_vibes": 0.45},
         "techno": {"air": 0.09, "answer_vibes": 0.55}})


def songs() -> list[dict]:
    return versions(IDEA, ["ambient", "progressive", "trance", "techno"])      # breakbeat, down-tempo, drum and bass: scrapped
