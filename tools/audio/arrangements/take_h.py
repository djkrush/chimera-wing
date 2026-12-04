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
    sounds={"kick": "kick_real", "snare": "snare_crisp", "bass": "bass_pluck", "melody": "glock"})


def songs() -> list[dict]:
    return versions(IDEA)
