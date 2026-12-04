"""Take B, redone on the approved instruments: A minor at 108 BPM, the rolling sub the owner called "very good"
under Am F G Em, a breakdown that turns to A major. Uses the piano trick."""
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
    beat=(dict(K="x......x..x.....", S="....x.......x..."),
          dict(K="x......x..x..x..", S="....x.......x...")),
    trick=True,
    sounds={"kick": "kick_deep", "snare": "snare_crisp", "bass": "bass_pluck", "melody": "lead_soft",
            "breakbeat/answer": "grand", "dnb/answer": "grand", "dnb/melody": "grand"},      # the reworks: piano where the bells were;
                                 # he muted the drum and bass tune on the soft lead, so the piano plays it
    mix={"breakbeat": {"air": 0, "mallets": 0.85, "tune": 1.0},                                     # rework
         "ambient": {"shakes": 1.2, "tune": 0.6, "bells": 0.95, "piano": 1.6},                      # candidate
         "progressive": {"hats": 0.7, "shakes": 0.45, "air": 0.45, "tune": 0.65, "bells": 0.8},     # candidate
         "trance": {"shakes": 0.8, "plucks": 0.8, "air": 0.35, "mallets": 0.95, "tune": 0.7, "bells": 0.85},      # candidate
         "techno": {"figure": 1.3, "air": 0.35, "tune": 0.6, "hats": 1.0},                          # candidate
         })                                                                                         # dnb: rework


def songs() -> list[dict]:
    return versions(IDEA, ["ambient", "progressive", "trance", "techno"]) + jingles(IDEA)      # breakbeat, down-tempo, drum and bass: scrapped
