"""Take C, redone on the approved instruments: G major with a flat seventh at 120 BPM, bright. The bass is a
one-note riff with a minor-third colour note; the breakdown turns eerie (G minor)."""
from styles import *

IDEA = Idea(
    id="take_c", title="Take C", home="G", minor=False, bpm=120,
    chords=("G", "G", "F", "G"), turn=("Gm", "D#", "F", "Gm"),
    motif=("D5:2 B4:2 D5:2 G5:4 R:2 E5:2 D5:2", "B4:2 D5:2 E5:2 D5:6 R:4",
           "C5:2 A4:2 C5:2 F5:4 R:2 E5:2 C5:2", "D5:4 B4:2 G4:2 A4:2 B4:6"),
    answer=("G5:3 E5:1 D5:2 B4:4 D5:2 E5:4", "G5:3 E5:1 D5:2 G5:6 R:4",
            "A5:3 F5:1 C5:2 F5:4 A5:2 G5:4", "G5:6 D5:2 B4:2 D5:6"),
    bass=("L..L.LT.L..L.H..", "L..L.LT.L.TL.L.H"),
    riff="x..x..x...x..x..",
    beat=(dict(K="x..x......x..x..", S="....x.......x...", G="......x........x"),
          dict(K="x.....x..xx.....", S="....x.......x...", G="..x............x")),
    sounds={"kick": "kick_real", "snare": "snare_fat", "bass": "bass_fm", "melody": "piano_fm"})


def songs() -> list[dict]:
    return [breakbeat(IDEA)]
