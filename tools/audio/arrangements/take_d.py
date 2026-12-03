"""Take D, written new: D minor at 114 BPM. A falling tune over Dm C Dm Am, a bass that leaves gaps and jumps
to the fifth, a breakdown that opens out to F major."""
from styles import *

IDEA = Idea(
    id="take_d", title="Take D", home="D", minor=True, bpm=114,
    chords=("Dm", "C", "Dm", "Am"), turn=("F", "C", "G", "A"),
    motif=("F5:2 E5:2 D5:4 A4:2 D5:2 F5:4", "E5:2 D5:2 C5:4 G4:2 C5:2 E5:4",
           "F5:2 G5:2 A5:4 F5:2 D5:2 F5:4", "E5:6 C5:2 A4:4 R:4"),
    answer=("A5:4 F5:2 D5:2 F5:2 A5:2 G5:4", "G5:4 E5:2 C5:2 E5:2 G5:2 F5:4",
            "F5:2 A5:2 D6:4 C6:2 A5:2 F5:4", "A5:8 E5:4 C5:4"),
    bass=("L.LHL.LLH.LHL.LL", "L.LHL.LFH.LHLFLH"),
    riff="x.....x..x....x.",
    beat=(dict(K="x.........xx....", S="....x.......x...", G=".......x.x......"),
          dict(K="x..x......x...x.", S="....x.......x...", G="......x..x......")),
    sounds={"kick": "kick_deep", "snare": "snare_clap", "bass": "bass_square", "melody": "lead_soft"})


def songs() -> list[dict]:
    return [breakbeat(IDEA)]
