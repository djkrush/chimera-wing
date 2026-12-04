"""Take F: C minor at 106 BPM, the slowest and heaviest. Long held notes over Cm G# D# A#, a bass riff with
gaps and a flat-seventh colour note; the bridge starts on the major chord a third up."""
from styles import *

IDEA = Idea(
    id="take_f", title="Take F", home="C", minor=True, bpm=106,
    chords=("Cm", "G#", "D#", "A#"), turn=("D#", "A#", "G#", "G"),
    motif=("G5:6 D#5:2 C5:4 D#5:4", "G#5:6 D#5:2 C5:4 D#5:4",
           "A#5:6 G5:2 D#5:4 G5:4", "F5:8 D5:4 A#4:4"),
    answer=("C5:2 D5:2 D#5:4 G5:4 D#5:4", "C5:2 D#5:2 G#5:4 G5:4 D#5:4",
            "D#5:2 G5:2 A#5:4 G5:4 D#5:4", "D5:4 F5:4 G5:8"),
    bass=("L.LL.HL.L.LLSH.L", "L.LL.HL.L.LLSHTL"),
    riff="..x...x..x..x...",
    beat=(dict(K="x.........x.x...", S="....x.......x..."),
          dict(K="x..x......x.....", S="....x.......x...")),
    sounds={"kick": "kick_deep", "snare": "snare_fat", "bass": "bass_fm", "melody": "lead_soft"},
    mix={"progressive": {"air": 0.3, "tune": 0.55},                                                 # candidate
         "trance": {"snare": 1.3, "hats": 1.35, "air": 0.3, "tune": 0.7}})                          # candidate


def songs() -> list[dict]:
    return versions(IDEA, ["progressive", "trance"])      # the other five: scrapped
