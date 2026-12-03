"""Take A: 104 BPM, E mixolydian. Riff alone, break and deep sub, a hook, the rolling-bass drop over
E B A D, a breakdown, the drop again with everything, and a turn back to the top. 64 bars, 2:28."""
from compose import *

KIND = {"E": "maj", "B": "maj", "A": "maj", "D": "maj", "G": "maj", "E7": "7"}
LOW = {"E": "E2", "B": "B1", "A": "A1", "D": "D2"}          # the rolling bass's low note
SUB = {"E": "E1", "B": "B1", "A": "A1", "D": "D2", "G": "G1", "E7": "E1"}

BREAK = [dict(K="x.....x...x.....", S="....x.......x...", G=".......x.x.....x"),
         dict(K="x..x......x..x..", S="....x.......x.x.", G=".x.....x.x......")]
BUSY = [dict(K="x.x...x...x..x..", S="....x.......x...", G=".......x.x.x...x"),
        dict(K="x..x..x...x.x...", S="....x.......x..x", G=".x.....x.x....x.")]
FILL = dict(K="x.....x.........", S="....x.......xxxx", T="........x.x.....", L=".........x.x....")
RISE = "Z:12 S:1:60 S:1:80 S:1:100 S:1:130"

RIFF = ["C5:1 R:1 F5:1 A5:1 R:1 F5:1 C6:1 R:1 B4:1 R:1 E5:1 G#5:1 R:1 E5:1 B5:1 R:1",
        "C5:1 R:1 F5:1 A5:1 R:1 C6:1 A5:1 R:1 B4:1 R:1 E5:1 G#5:1 R:1 B5:1 G#5:1 E5:1"]
HOOK = ["B5:3 G#5:1 B5:2 C#6:2 E6:4 D6:2 B5:2", "C#6:3 B5:1 G#5:2 F#5:2 G#5:6 R:2",
        "B5:3 G#5:1 B5:2 C#6:2 E6:3 F#6:1 E6:2 D6:2", "B5:6 A5:2 G#5:8",
        "E6:3 D6:1 B5:2 D6:2 E6:4 G#6:2 F#6:2", "E6:6 D6:2 B5:4 C#6:2 D6:2",
        "E6:2 D6:2 B5:2 A5:2 G#5:2 A5:2 B5:2 D6:2", "E6:12 R:4"]
RISE_LINE = ["G#5:2 B5:2 E6:4 D6:2 E6:2 B5:4", "F#5:2 B5:2 D#6:4 C#6:2 D#6:2 B5:4",
             "E5:2 A5:2 C#6:4 B5:2 C#6:2 A5:4", "F#5:2 A5:2 D6:6 E6:2 F#6:4"]
HIGH_LINE = ["G#6:4 E6:2 B5:2 E6:4 G#6:2 B6:2", "A6:2 G#6:2 F#6:4 D#6:4 B5:4",
             "C#6:2 E6:2 A6:4 G#6:2 E6:2 C#6:4", "D6:4 F#6:4 A6:4 F#6:2 E6:2"]
BELLS = ["B5:4 R:4 D6:4 R:4", "E6:6 R:2 B5:8", "A5:4 R:4 F#6:4 R:4", "D6:8 A5:8",
         "C#6:4 R:4 E6:4 A5:4", "E6:8 C#6:8", "B5:4 D6:4 G6:8", "E6:12 R:4"]


def root(b: Bar) -> str:
    return b.chord.rstrip("7")


def drums(b: Bar) -> str | None:
    if b.in_("intro"):
        return "R:8 Z:8" if b.last else None
    if b.in_("breakdown"):
        return RISE if b.last else lanes(K="x...............")
    if b.last and b.in_("groove", "hook", "drop", "drop2", "turn"):
        return lanes(**FILL)
    loop = BUSY if b.in_("drop", "drop2") else BREAK
    bar = dict(loop[b.i % 2])
    if b.first or (b.in_("drop", "drop2") and b.i == 8):
        bar["C"] = "x" + "." * 15
    return lanes(**bar)


def hats(b: Bar) -> str | None:
    if b.in_("intro"):
        return lanes(H="..o...o...o...o.") if b.i else None
    if b.in_("breakdown"):
        return None if b.last else lanes(Y="x...x...x...x...", H="..o...o...o...o.")
    if b.in_("drop", "drop2"):
        return lanes(H="XoxoXoxoXoxoXo.o", O="..............x.")
    return lanes(H="X.o.x.o.X.o.x.o.") if b.i % 2 == 0 else lanes(H="X.o.x.o.X.o.x...", O="..............x.")


def sub(b: Bar) -> str | None:
    if b.in_("intro"):
        return "E1:16:70" if b.i >= 2 else None
    if b.in_("breakdown"):
        return f"{SUB[b.chord]}:16:70"
    if b.in_("drop", "drop2"):
        return f"{SUB[b.chord]}:14 R:2"
    return "E1:8 R:2 E1:2 R:2 B1:2" if b.i % 2 == 0 else "E1:6 R:2 B1:4 R:2 D2:2"


def rolling(b: Bar) -> str | None:
    if b.in_("drop", "drop2"):
        return roll(LOW[b.chord], "LLLHLLHLLLHLHLLH" if b.i % 2 == 0 else "LLHLLLHLHLLHLLHH")


def piano(b: Bar) -> str | None:
    if b.in_("intro", "turn") or (b.in_("groove") and b.i >= 4):
        return RIFF[b.i % 2]
    if b.in_("drop", "drop2"):
        return pat("..x..x..x...x.x.", chord(LOW[b.chord][:-1] + "4", "maj"))


def stabs(b: Bar) -> str | None:
    if b.in_("hook"):
        return pat("..x.....x..x....", "E3")
    if b.in_("drop2"):
        return pat("x.....x..x....x.", root(b) + "3")


def strings(b: Bar) -> str | None:
    if b.in_("intro") and b.i == 0:
        return None
    return chord(root(b) + "3", KIND[b.chord]) + ":16"


def choir(b: Bar) -> str | None:
    if b.in_("breakdown", "drop2"):
        return chord(root(b) + "4", KIND[b.chord]) + ":16"


def hoover(b: Bar) -> str | None:
    if b.in_("drop", "drop2"):
        if b.i % 4 == 0:
            return f"{root(b)}3:6 R:10"
        if b.i % 4 == 3:
            return f"R:8 {root(b)}3:8"


def lead(b: Bar) -> str | None:
    if b.in_("hook"):
        return HOOK[b.i]
    if b.in_("drop") and b.i >= 8:
        return (RISE_LINE if b.i < 12 else HIGH_LINE)[b.i % 4]
    if b.in_("drop2"):
        return (HIGH_LINE if b.i % 8 < 4 else RISE_LINE)[b.i % 4]


def bells(b: Bar) -> str | None:
    if b.in_("breakdown"):
        return BELLS[b.i]


def epiano(b: Bar) -> str | None:
    if b.in_("breakdown") and not b.last:
        t = tones(root(b) + "4", "maj")
        return seq([t[0], t[1], t[2], up(t[0]), t[2], t[1], t[2], up(t[0])], 2)


def shimmer(b: Bar) -> str | None:
    if b.in_("drop2"):
        t = tones(root(b) + "5", "maj")
        return seq([t[0], t[1], t[2], t[1], up(t[0]), t[2], t[1], t[2]] * 2)


def song() -> dict:
    a = Arrangement("acen_a", "Take A", bpm=104, echo=ECHO_104, swing=0.08, level=0.75)
    a.section("intro", ["E"] * 4)
    a.section("groove", ["E"] * 8)
    a.section("hook", ["E"] * 8)
    a.section("drop", ["E", "B", "A", "D"] * 4)
    a.section("breakdown", ["E7", "E7", "D", "D", "A", "A", "G", "A"])
    a.section("drop2", ["E", "B", "A", "D"] * 4)
    a.section("turn", ["E"] * 4)
    a.track("kit2", drums, vol=0.85, drive=2.0)
    a.track("kit2", hats, vol=0.85, drive=1.5)
    a.track("subdeep", sub, vol=0.8, gate=0.98)
    a.track("bassroll", rolling, vol=0.5, drive=1.5)
    a.track("pianobright", piano, vol=0.3, pan=0.3, echo=0.35)
    a.track("stabmaj", stabs, vol=0.22, pan=-0.2, echo=0.3)
    a.track("strings", strings, vol=0.14, pan=-0.3, echo=0.2, gate=1)
    a.track("choir", choir, vol=0.13, pan=0.3, echo=0.5, gate=1)
    a.track("hoover", hoover, vol=0.2, bend=-12, bend_t=0.12, echo=0.2)
    a.track("lead", lead, vol=0.22, echo=0.35, vib=0.006)
    a.track("bell", bells, vol=0.14, pan=-0.4, echo=0.5)
    a.track("epiano", epiano, vol=0.26, pan=0.3, echo=0.45)
    a.track("sq25", shimmer, vol=0.07, pan=-0.4, echo=0.5, gate=0.6)
    return a.build()
