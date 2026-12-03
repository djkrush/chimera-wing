"""Take C: 120 BPM, on G, the whole song on one bass note. Pads and a bell alone, a bass that dives an octave
into the break, a one-bar bass riff whose rhythm is the hook, a lift to F and back, a bright breakdown, the
riff again with a higher lead, and bass and drums alone before the top. 64 bars, 2:08."""
from compose import *

KIND = {"G": "maj", "D#": "maj", "F": "maj", "A#": "maj", "C": "maj", "D": "maj"}
RIFF = "{r}:1 R:1 {r}:1 {r}:1 R:2 {c}:1 {r}:1 R:2 {r}:1 R:1 {r}:1 {c}:1 {r}:1 R:1"
SPARE = "{r}:1 R:1 {r}:1 R:7 {r}:1 R:5"
COLOUR = {"G": "A#", "F": "G#"}            # the riff's second note: a minor third above its root

BREAK = [dict(K="x.....x..x......", S="....x.......x...", G="..x....x.......x"),
         dict(K="x.....x..x..x...", S="....x.......x...", G="..x....x......x.")]
FILL = dict(K="x.......x.......", S="....x......xx.xx", T=".........x......", L="..........x..x..")
RISE = "Z:12 S:1:60 S:1:80 S:1:100 S:1:130"

MOTIF = ["D6:2 R:1 D6:1 F6:2 D6:2 A#5:2 C6:2 D6:4", "D6:2 R:1 D6:1 F6:2 G6:2 F6:2 D6:2 C6:4",
         "A#5:2 R:1 A#5:1 C6:2 D6:2 F6:4 D6:4", "G6:6 F6:2 D6:8"]
HIGH = ["G6:2 R:1 G6:1 A#6:2 G6:2 F6:2 D6:2 F6:4", "G6:2 R:1 G6:1 A#6:2 C7:2 A#6:2 G6:2 F6:4",
        "D6:2 R:1 D6:1 F6:2 G6:2 A#6:4 G6:4", "D7:6 C7:2 G6:8"]
OPEN_BELL = ["D6:4 R:4 B5:4 R:4", "G6:6 R:2 D6:8", "A#5:4 R:4 G6:4 R:4", "D#6:8 G5:8"]
BRIGHT = ["G6:4 R:4 A#6:4 G6:4", "D#6:8 A#5:8", "F6:4 R:4 D6:4 A#5:4", "D6:12 R:4",
          "E6:4 R:4 G6:4 C6:4", "G6:8 E6:8", "F#6:4 A6:4 D7:8", "A6:12 R:4"]


def riff(b: Bar, shape: str, octave: int) -> str:
    return shape.format(r=f"{b.chord}{octave}", c=f"{COLOUR[b.chord]}{octave}")


def drums(b: Bar) -> str | None:
    if b.in_("open"):
        return "R:8 Z:8" if b.last else None
    if b.in_("breakdown"):
        return RISE if b.last else None
    if b.last:
        return lanes(**FILL)
    bar = dict(BREAK[b.i % 2])
    if b.first or (b.in_("riff", "riff2") and b.i == 8):
        bar["C"] = "x" + "." * 15
    return lanes(**bar)


def hats(b: Bar) -> str | None:
    if b.in_("open"):
        return lanes(H="x...o...x...o.o.") if b.i >= 4 else None
    if b.in_("breakdown"):
        return None if b.last else lanes(Y="x...x...x...x...")
    if b.in_("alone"):
        return lanes(H="X.o.x.o.X.o.x.o.")
    return lanes(H="X.xoX.xoX.xoX.x.", O="...............x") if b.i % 2 else lanes(H="XoxoX.xoXoxoX.xo")


def sub(b: Bar) -> str | None:
    if b.in_("riff", "lift", "riff2"):
        return riff(b, RIFF, 1)
    if b.in_("alone"):
        return riff(b, SPARE, 1)
    if b.in_("breakdown") and not b.last:
        return f"{b.chord}{1 if b.chord in ('G', 'A#', 'F') else 2}:16:70"


def dive(b: Bar) -> str | None:
    if b.in_("open") and b.last:            # falls an octave through the bar, landing on the riff's first note
        return "G1:16"


def bass(b: Bar) -> str | None:
    if b.in_("riff", "lift", "riff2"):
        return riff(b, RIFF, 2)
    if b.in_("alone"):
        return riff(b, SPARE, 2)


def piano(b: Bar) -> str | None:
    if b.in_("lift", "riff2") or (b.in_("riff") and b.i >= 8):
        return pat(".x..x...x..x..x.", chord(b.chord + "3", "maj", 1))


def stabs(b: Bar) -> str | None:
    if b.in_("lift", "riff2"):
        return pat("x......x..x.....", b.chord + "3")


def strings(b: Bar) -> str | None:
    if b.in_("alone"):
        return None
    return chord(b.chord + "3", KIND[b.chord]) + ":16"


def choir(b: Bar) -> str | None:
    if b.in_("open", "lift", "breakdown", "riff2"):
        return chord(b.chord + "4", KIND[b.chord]) + ":16"


def hoover(b: Bar) -> str | None:
    if b.in_("riff", "riff2") and b.i % 8 == 0:
        return "G3:6 R:10"
    if b.in_("lift") and b.i % 2 == 0:
        return f"{b.chord}3:4 R:12"


def lead(b: Bar) -> str | None:
    if b.in_("riff") and b.i >= 8:
        return MOTIF[b.i % 4]
    if b.in_("lift"):
        return MOTIF[2 + b.i % 2]
    if b.in_("riff2"):
        return (HIGH if b.i < 8 else MOTIF)[b.i % 4]


def bells(b: Bar) -> str | None:
    if b.in_("open"):
        return OPEN_BELL[b.i % 4]
    if b.in_("breakdown"):
        return BRIGHT[b.i]


def epiano(b: Bar) -> str | None:
    if b.in_("breakdown") and not b.last:
        t = tones(b.chord + "4", "maj")
        return seq([t[0], t[2], t[1], up(t[0]), t[2], up(t[1]), up(t[0]), t[2]], 2)


def shimmer(b: Bar) -> str | None:
    if b.in_("riff2"):
        t = tones("G5", "5")
        return seq([t[0], t[1], up(t[0]), t[1], "A#5", t[1], up(t[0]), t[1]] * 2)


def song() -> dict:
    a = Arrangement("acen_c", "Take C", bpm=120, echo={"delay": 0.125, "fb": 0.35, "mix": 0.3, "tone": 3200}, swing=0.05, level=0.75)
    a.section("open", ["G", "G", "D#", "D#"] * 2)
    a.section("riff", ["G"] * 16)
    a.section("lift", ["F", "F", "G", "G"] * 2)
    a.section("breakdown", ["D#", "D#", "A#", "A#", "C", "C", "D", "D"])
    a.section("riff2", ["G"] * 16)
    a.section("alone", ["G"] * 8)
    a.track("kit2", drums, vol=0.85, drive=2.0)
    a.track("kit2", hats, vol=0.8, drive=1.5)
    a.track("subdeep", sub, vol=0.85, gate=0.95)
    a.track("subdeep", dive, vol=0.7, bend=12, bend_t=1.6, gate=1)
    a.track("bassroll", bass, vol=0.42, drive=1.5)
    a.track("pianobright", piano, vol=0.26, pan=0.3, echo=0.3)
    a.track("stabmaj", stabs, vol=0.2, pan=-0.2, echo=0.3)
    a.track("strings", strings, vol=0.14, pan=-0.3, echo=0.2, gate=1)
    a.track("choir", choir, vol=0.12, pan=0.3, echo=0.5, gate=1)
    a.track("hoover", hoover, vol=0.2, bend=-12, bend_t=0.12, echo=0.2)
    a.track("lead", lead, vol=0.22, echo=0.3, vib=0.006)
    a.track("bell", bells, vol=0.15, pan=-0.4, echo=0.5)
    a.track("epiano", epiano, vol=0.26, pan=0.3, echo=0.45)
    a.track("sq25", shimmer, vol=0.07, pan=-0.45, echo=0.4, gate=0.6)
    return a.build()
