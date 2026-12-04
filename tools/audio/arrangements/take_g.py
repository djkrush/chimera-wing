"""Take G: D minor at 110 BPM, the tune on the grand piano: a figure that climbs to the same high note over each
chord of Dm A# F C. A rolling sub with few octave jumps."""
from styles import *

IDEA = Idea(
    id="take_g", title="Take G", home="D", minor=True, bpm=110,
    chords=("Dm", "A#", "F", "C"), turn=("F", "C", "A#", "A"),
    motif=("A4:2 D5:2 F5:4 E5:2 D5:2 A4:4", "A#4:2 D5:2 F5:4 E5:2 D5:2 A#4:4",
           "A4:2 C5:2 F5:4 G5:2 F5:2 C5:4", "E5:4 G5:4 E5:2 C5:6"),
    answer=("D5:4 F5:2 A5:6 G5:2 F5:2", "D5:4 F5:2 A#5:6 A5:2 F5:2",
            "C5:4 F5:2 A5:6 G5:2 F5:2", "G5:4 E5:4 D5:8"),
    bass=("LLHLLHLLLLHLLHLL", "LLHLLHLLLHHLLHLF"),
    riff="...x..x...x..x..",
    beat=(dict(K="x.....x.....x...", S="....x.......x..."),
          dict(K="x.....x...x.x...", S="....x.......x...")),
    trick=True,
    sounds={"kick": "kick_deep", "snare": "snare_fat", "bass": "bass_pluck", "melody": "grand",
            "breakbeat/answer": "grand"},                             # the rework: piano where the bells were
    mix={"breakbeat": {"air": 0.3, "mallets": 0},                                                   # rework
         "downtempo": {"tune": 0.65},                                                               # candidate
         "ambient": {"tune": 0.5, "bells": 0.4},                                                    # candidate
         "progressive": {"air": 0.2},                                                               # candidate
         "trance": {"shakes": 0.5, "air": 0.2, "tune": 0.1},                                        # candidate
         "techno": {"hats": 1.3, "air": 0.25}})                                                     # candidate


def songs() -> list[dict]:
    return versions(IDEA, ["breakbeat", "downtempo", "ambient", "progressive", "trance", "techno"])      # drum and bass: scrapped
