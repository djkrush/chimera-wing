"""Take B, redone on the approved instruments: A minor at 108 BPM, the rolling sub the owner called "very good"
under Am F G Em, a breakdown that turns to A major. Its four versions show the styles."""
from styles import *

IDEA = Idea(
    id="take_b", title="Take B", home="A", minor=True, bpm=108,
    chords=("Am", "F", "G", "Em"), turn=("A", "F", "G", "E"),
    motif=("A4:3 C5:1 E5:2 A5:4 G5:2 E5:4", "F5:3 C5:1 F5:2 A5:4 G5:2 F5:2 C5:2",
           "D5:3 B4:1 D5:2 G5:4 F5:2 D5:4", "E5:6 D5:2 B4:8"),
    answer=("A4:2 C5:2 E5:2 A5:2 G5:4 E5:2 C5:2", "A4:2 C5:2 F5:2 A5:2 G5:4 F5:4",
            "B4:2 D5:2 G5:2 B5:2 A5:4 G5:2 D5:2", "B5:4 G5:4 E5:8"),
    bass=("LLHLLLHLLHLLLHLH", "LHLLHLLLHLLHLLHL"),
    riff="..x..x....x..x..",
    beat=(dict(K="x......x..x.....", S="....x.......x...", G="..x......x.....x"),
          dict(K="x.x....x..x..x..", S="....x.......x...", G=".........x....x.")),
    sounds={"kick": "kick_deep", "snare": "snare_crisp", "bass": "bass_pluck", "melody": "lead_saw"})


def songs() -> list[dict]:
    return versions(IDEA)
