"""Take B: 108 BPM, A minor, darker. Sparse bass stabs in the dark, the break, then a rolling sub that runs
under everything over Am F G Em; a stretch of bass and drums alone, a breakdown, and the spine again with a
higher lead. 64 bars, 2:22."""
from compose import *

KIND = {"A": "min", "F": "maj", "G": "maj", "Em": "min", "E": "maj"}
LOW = {"A": "A1", "F": "F1", "G": "G1", "Em": "E1", "E": "E1"}
LOOP = ["A", "F", "G", "Em"]

BREAK = [dict(K="x......x..x.....", S="....x.......x...", G="..x......x.....x"),
         dict(K="x......x..x..x..", S="....x.......x...", G="..x......x....x.")]
FILL = dict(K="x.......x.......", S="....x.....x.xxxx", L="......x.x.......", T=".......x.x......")
RISE = "Z:12 S:1:60 S:1:80 S:1:100 S:1:130"
STABS = ["A2:1 R:1 A2:1 R:3 A1:1 R:1 E2:1 R:7", "A2:1 R:1 A2:1 R:3 A1:1 R:1 E2:1 R:1 G2:1 R:3 A2:1 R:1"]

LINE = ["E6:3 C6:1 E6:2 A6:4 G6:2 E6:4", "F6:3 C6:1 F6:2 A6:4 G6:2 F6:2 C6:2",
        "D6:3 B5:1 D6:2 G6:4 F6:2 D6:4", "E6:6 D6:2 B5:4 G5:2 B5:2"]
CLIMB = ["A5:2 C6:2 E6:2 A6:2 G6:4 E6:2 C6:2", "A5:2 C6:2 F6:2 A6:2 G6:4 F6:4",
         "B5:2 D6:2 G6:2 B6:2 A6:4 G6:2 D6:2", "B6:4 G6:4 E6:8"]
BELLS = ["E6:4 R:4 C6:4 R:4", "F6:6 R:2 A5:8", "D6:4 R:4 B5:4 G5:4", "G#5:8 B5:4 E6:4",
         "A6:4 R:4 E6:4 C6:4", "C6:8 F6:8", "B5:4 D6:4 G6:8", "E6:12 R:4"]


def root(b: Bar) -> str:
    return b.chord[0]


def drums(b: Bar) -> str | None:
    if b.in_("dark"):
        return lanes(K="x...............") if b.i < 4 else lanes(K="x.........x.....")
    if b.in_("breakdown"):
        return RISE if b.last else None
    if b.last:
        return lanes(**FILL)
    bar = dict(BREAK[b.i % 2])
    if b.in_("spine", "spine2"):
        bar["P"] = "....x.......x..."
    if b.first or (b.in_("spine", "spine2") and b.i == 8):
        bar["C"] = "x" + "." * 15
    return lanes(**bar)


def hats(b: Bar) -> str | None:
    if b.in_("dark"):
        return lanes(H="..o...o...o...o.")
    if b.in_("breakdown"):
        return None if b.last else lanes(Y="x...x...x...x...")
    if b.in_("build"):
        return lanes(H="X.o.x.o.X.o.x.o.")
    return lanes(H="X.xoX.xoX.xoX.x.", O="...............x") if b.i % 2 else lanes(H="X.xoX.xoX.xoX.xo")


def sub(b: Bar) -> str | None:
    if b.in_("dark"):
        return "A1:16:60" if b.i >= 4 else None
    if b.in_("build"):
        return "A1:8 R:2 A1:2 R:4" if b.i % 2 == 0 else "A1:6 R:2 E1:4 R:2 G1:2"
    if b.in_("breakdown"):
        return f"{LOW[b.chord]}:16:70"
    return roll(LOW[b.chord], "LLHLLLHLLHLLLHLH" if b.i % 2 == 0 else "LHLLHLLLHLLHLLHL")


def bass(b: Bar) -> str | None:
    if b.in_("dark", "build"):
        return STABS[b.i % 2]
    if b.in_("spine", "alone", "spine2"):       # the sub's line an octave up, for definition
        return roll(up(LOW[b.chord]), "LLHLLLHLLHLLLHLH" if b.i % 2 == 0 else "LHLLHLLLHLLHLLHL")


def piano(b: Bar) -> str | None:
    if b.in_("build", "spine", "spine2"):
        return pat("..x..x....x..x..", chord(root(b) + "3", KIND[b.chord], 1))


def stabs(b: Bar) -> str | None:
    if b.in_("spine2") or (b.in_("spine") and b.i >= 8):
        return pat("x.....x....x....", root(b) + "3") if KIND[b.chord] == "min" else f"stabmaj@{root(b)}3:1 R:5 stabmaj@{root(b)}3:1 R:4 stabmaj@{root(b)}3:1 R:4"


def strings(b: Bar) -> str | None:
    if b.in_("alone"):
        return None
    return chord(root(b) + "3", KIND[b.chord]) + ":16"


def choir(b: Bar) -> str | None:
    if b.in_("dark"):
        return "A4+E5:16" if b.i >= 4 else None
    if b.in_("breakdown", "spine2"):
        return chord(root(b) + "4", KIND[b.chord]) + ":16"


def hoover(b: Bar) -> str | None:
    if b.in_("dark"):
        return ["A2:16", "A#2:16", "A2:8 C3:8", "E2:16"][b.i - 4] if b.i >= 4 else None
    if b.in_("spine", "spine2") and b.i % 4 == 0:
        return f"{root(b)}3:6 R:10"


def lead(b: Bar) -> str | None:
    if b.in_("spine") and b.i >= 8:
        return LINE[b.i % 4]
    if b.in_("spine2"):
        return (CLIMB if b.i < 8 else LINE)[b.i % 4]


def bells(b: Bar) -> str | None:
    if b.in_("breakdown"):
        return BELLS[b.i]


def epiano(b: Bar) -> str | None:
    if b.in_("breakdown") and not b.last:
        t = tones(root(b) + "4", KIND[b.chord])
        return seq([t[0], t[2], up(t[0]), t[1], t[2], up(t[1]), up(t[0]), t[2]], 2)


def shimmer(b: Bar) -> str | None:
    if b.in_("alone", "spine2"):
        t = tones(root(b) + "5", KIND[b.chord])
        return seq([up(t[0]), t[2], t[1], t[2], t[0], t[2], t[1], t[2]] * 2)


def song() -> dict:
    a = Arrangement("acen_b", "Take B", bpm=108, echo=ECHO_108, swing=0.06, level=0.75)
    a.section("dark", ["A"] * 8)
    a.section("build", ["A"] * 8)
    a.section("spine", LOOP * 4)
    a.section("alone", LOOP * 2)
    a.section("breakdown", ["A", "F", "G", "E", "A", "F", "G", "E"])
    a.section("spine2", LOOP * 4)
    a.track("kit2", drums, vol=0.85, drive=2.0)
    a.track("kit2", hats, vol=0.8, drive=1.5)
    a.track("subdeep", sub, vol=0.8, gate=0.9)
    a.track("bassroll", bass, vol=0.36, drive=1.5)
    a.track("pianobright", piano, vol=0.26, pan=0.3, echo=0.3)
    a.track("stabmin", stabs, vol=0.22, pan=-0.2, echo=0.3)
    a.track("strings", strings, vol=0.14, pan=-0.3, echo=0.2, gate=1)
    a.track("choir", choir, vol=0.13, pan=0.3, echo=0.5, gate=1)
    a.track("hoover", hoover, vol=0.2, bend=-12, bend_t=0.15, echo=0.2)
    a.track("lead", lead, vol=0.22, echo=0.3, vib=0.006)
    a.track("bell", bells, vol=0.14, pan=-0.4, echo=0.5)
    a.track("epiano", epiano, vol=0.26, pan=0.3, echo=0.45)
    a.track("sq25", shimmer, vol=0.07, pan=-0.45, echo=0.4, gate=0.6)
    return a.build()
