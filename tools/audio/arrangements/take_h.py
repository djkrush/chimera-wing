"""Take H: B minor at 118 BPM, the fastest and brightest of the set. A tune in bells that swings down and back
up over Bm G D A; a bass with gaps."""
from styles import *

IDEA = Idea(
    id="take_h", title="Take H", home="B", minor=True, bpm=118,
    chords=("Bm", "G", "D", "A"), turn=("D", "A", "G", "F#"),
    motif=("F#5:4 D5:2 B4:2 D5:4 F#5:4", "G5:4 D5:2 B4:2 D5:4 G5:4",
           "A5:4 F#5:2 D5:2 F#5:4 A5:4", "E5:6 C#5:2 A4:8"),
    answer=("B5:2 A5:2 F#5:4 D5:4 F#5:4", "B5:2 A5:2 G5:4 D5:4 G5:4",
            "A5:2 F#5:2 D5:4 F#5:4 A5:4", "C#5:4 E5:4 F#5:8"),
    bass=("L.LH.LL.LH.L.LHL", "L.LH.LL.LH.LFLHL"),
    riff="x...x..x..x.....",
    beat=(dict(K="x..x......x.....", S="....x.......x..."),
          dict(K="x..x....x.x.....", S="....x.......x...")),
    sounds={"kick": "kick_real", "snare": "snare_crisp", "bass": "bass_pluck", "melody": "glock",
            "dnb/answer": "grand"},                                   # the rework: piano where the second bells were
    mix={"ambient": {"tune": 0.55, "bells": 0.65, "piano": 1.9},                                    # candidate
         "progressive": {"piano": 1.35, "air": 0.2, "tune": 0.45},                                  # candidate
         "techno": {"hats": 1.45, "shakes": 0.8, "tune": 0.7, "air": 1.0},                          # candidate
         "dnb": {"tune": 0.75}})                                                                    # rework


def songs() -> list[dict]:
    return versions(IDEA, ["ambient", "progressive", "techno", "dnb"])      # breakbeat, down-tempo, trance: scrapped
