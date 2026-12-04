"""Take E: E minor at 112 BPM. A tune that falls bar by bar and lifts at the end, over Em D C D, on a rolling
sub; the bridge opens to G major."""
from styles import *

IDEA = Idea(
    id="take_e", title="Take E", home="E", minor=True, bpm=112,
    chords=("Em", "D", "C", "D"), turn=("G", "D", "C", "B"),
    motif=("B4:4 E5:2 G5:2 F#5:4 E5:4", "A4:4 D5:2 F#5:2 E5:4 D5:4",
           "G4:4 C5:2 E5:2 D5:4 C5:4", "D5:6 F#5:2 A5:8"),
    answer=("E5:2 G5:2 B5:4 A5:2 G5:2 E5:4", "D5:2 F#5:2 A5:4 G5:2 F#5:2 D5:4",
            "C5:2 E5:2 G5:4 F#5:2 E5:2 C5:4", "D5:4 F#5:4 E5:8"),
    bass=("LLLHLLHLLLLHLLHL", "LLLHLLHLLHLHLLHH"),
    riff=".x..x..x...x..x.",
    beat=(dict(K="x.....x...x.....", S="....x.......x..."),
          dict(K="x.....x...x..x..", S="....x.......x...")),
    sounds={"kick": "kick_real", "snare": "snare_fat", "bass": "bass_square", "melody": "vibes"})


def songs() -> list[dict]:
    return versions(IDEA)
