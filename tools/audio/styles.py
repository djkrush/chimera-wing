"""A song idea, and the styles that turn one into a song. Used by the arrangement files.

An Idea is what makes a song that song: its home note, its chords, a four-bar tune and its answer, the shape of
its bass, the rhythm of its chords and its own drum break. A style is everything else: tempo, beat, which
instruments, how the layers arrive and leave. Any idea plays in any style, so the game can have a new song for
every place (a new idea) with one feel (the same styles), and any song in another mood (another style):

    breakbeat     the game's main style, after the owner's five training tracks: 104 to 121 BPM, a syncopated
                  break, a rolling sub, a breakdown and a return (docs/research/acen-study.md)
    downtempo     the same idea slow and loose, about four fifths of its tempo
    ambient       no drums: pads, the tune at half speed on mallets, a soft sub
    progressive   a steady four-to-the-bar kick near 124 BPM, long builds, one long breakdown
    dnb           drum and bass at 172 BPM: a two-step break, the tune at half speed over it

    from styles import *
    IDEA = Idea(id="my_song", title="My song", home="A", minor=True, bpm=108, ...)
    def songs():
        return versions(IDEA)                  # the breakbeat song and its four versions
        # or [breakbeat(IDEA)], or versions(IDEA, ["ambient"])

How to write an idea that sounds right is the skill .claude/skills/acen-songs/SKILL.md; how the versions work
and how to add a style, .claude/skills/song-versions/SKILL.md. Every instrument here is one the owner approved
(hifi.APPROVED); compose.Arrangement.build refuses anything else.
"""
import re
import sys
import zlib
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import compose
import hifi
from compose import *

__all__ = ["Idea", "versions", "breakbeat", "downtempo", "ambient", "progressive", "dnb", "STYLES"]

REFERENCE_HOMES = ("F#", "F", "A#")       # the training tracks' home notes: a new song uses another
CHORD = re.compile(r"^([A-G]#?)(maj7|sus4|sus2|m7|m|7|)$")
KINDS = {"": "maj", "m": "min", "7": "7", "m7": "m7", "maj7": "maj7", "sus4": "sus4", "sus2": "sus2"}
SOUNDS = {"kick": "Kick drum", "snare": "Snare drum", "bass": "Moving bass", "melody": "Melody"}
TUNE_LOW, TUNE_HIGH = "A3", "D6"


@dataclass(frozen=True)
class Idea:
    id: str
    title: str
    home: str                    # the home note's name: "A"
    minor: bool
    bpm: float                   # its tempo as a breakbeat song, 104 to 121
    chords: tuple                # four chords, a bar each, under the main section: ("Am", "F", "G", "Em")
    turn: tuple                  # four chords for the breakdown: the opposite mood
    motif: tuple                 # the tune: four bars of tokens, between A3 and D6
    answer: tuple                # four bars that answer it
    bass: tuple                  # two bars of bass shape (compose.roll): ("LLHLLLHLLHLLLHLH", "LHLLHLLLHLLHLLHL")
    riff: str                    # the chords' rhythm, one bar (compose.pat): "..x..x....x..x.."
    beat: tuple                  # its break, two bars: (dict(K=..., S=..., G=...), dict(...))
    sounds: dict = field(default_factory=dict)      # for the breakbeat song: kick, snare, bass, melody

    def problems(self) -> list[str]:
        """What is wrong with the idea, as sentences; [] when it can be played."""
        out = []
        if not re.fullmatch(r"[a-z][a-z0-9_]*", self.id):
            out.append("the id is small letters, digits and underscores")
        if self.home in REFERENCE_HOMES or self.home not in compose.PITCHES:
            out.append(f"home '{self.home}' must be a note name and not one the training tracks use {REFERENCE_HOMES}")
        if not 104 <= self.bpm <= 121:
            out.append("bpm must be from 104 to 121")
        for label, chords in (("chords", self.chords), ("turn", self.turn)):
            if len(chords) != 4 or not all(CHORD.match(c) for c in chords):
                out.append(f"{label} must be four chords such as Am, F, G7, Em")
        for label, lines in (("motif", self.motif), ("answer", self.answer)):
            if len(lines) != 4:
                out.append(f"{label} must be four bars")
                continue
            for i, text in enumerate(lines):
                try:
                    if steps_of(text) != BAR:
                        out.append(f"{label} bar {i + 1} is {steps_of(text)} steps, not {BAR}")
                    notes = [midi(n) for head, _, _ in parts(text) if head != "R" for n in head.split("+")]
                    if notes and not midi(TUNE_LOW) <= min(notes) <= max(notes) <= midi(TUNE_HIGH):
                        out.append(f"{label} bar {i + 1} leaves {TUNE_LOW} to {TUNE_HIGH}")
                except (ValueError, IndexError):
                    out.append(f"{label} bar {i + 1} is not tokens: {text}")
        if tuple(self.motif) == tuple(self.answer):
            out.append("the answer must differ from the motif")
        if len(self.bass) != 2 or not all(re.fullmatch(r"[LHTFSlhtfs.]{16}", s) and s[0] in "LH" for s in self.bass):
            out.append("bass must be two shapes of 16 from L H T F S l h t f s . that start on L or H")
        if not re.fullmatch(r"[xXo.\-]{16}", self.riff) or sum(c in "xXo" for c in self.riff) < 2:
            out.append("riff must be 16 of x X o - . with two hits or more")
        if len(self.beat) != 2 or not all(set(b) <= set("KSG") and {"K", "S"} <= set(b) and all(re.fullmatch(r"[x.]{16}", v) for v in b.values())
                                          for b in self.beat):
            out.append("beat must be two bars, each a dict of K and S (and G) lanes of 16 x or .")
        elif not all(b["S"][4] == "x" and b["S"][12] == "x" and b["K"][0] == "x" for b in self.beat):
            out.append("a break has its kick on step 1 and its snare on steps 5 and 13")
        for key, value in self.sounds.items():
            if key not in SOUNDS or value not in hifi.APPROVED[SOUNDS[key]]:
                out.append(f"sounds['{key}'] = '{value}': choose from {hifi.APPROVED.get(SOUNDS.get(key, ''), sorted(SOUNDS))}")
        return out


# ---- what every style shares -------------------------------------------------------------------------------------
def chord_of(symbol: str) -> tuple[str, str]:
    m = CHORD.match(symbol)
    return m.group(1), KINDS[m.group(2)]


def low(symbol: str) -> str:
    """The chord's bass note, between E1 and D#2: where a sub is felt and speakers still have something."""
    root = chord_of(symbol)[0]
    return root + ("1" if midi(root + "1") >= midi("E1") else "2")


def voicing(symbol: str, inversion: int = 0, octave: int = 3) -> str:
    root, kind = chord_of(symbol)
    return chord(f"{root}{octave}", kind, inversion)


def pick(idea: Idea, salt: str, options: list):
    """One of the options, always the same one for the same idea: how two ideas in one style come to differ."""
    return options[zlib.crc32(f"{idea.id}/{salt}".encode()) % len(options)]


def halve(shape: str) -> str:
    """A bass shape at half its density, as eight notes of two steps."""
    return "".join(ch + ("-" if ch != "." else ".") for ch in shape[::2])


def shaped(note: str, shape: str) -> str:
    """compose.roll, with - holding the note before it."""
    out: list[tuple[str, int, str]] = []
    for ch in shape:
        if ch == "-" and out:
            out[-1] = (out[-1][0], out[-1][1] + 1, out[-1][2])
        else:
            out += parts(roll(note, "." if ch == "-" else ch))
    return " ".join(f"{h}:{n}{l}" for h, n, l in out)


def without(shape: str, steps: tuple) -> str:
    return "".join("." if i in steps else ch for i, ch in enumerate(shape))


def line(lines: tuple, b: Bar, hold: int = 1) -> str:
    """The tune's bar for a bar of the song; with hold 2 the tune is at half speed."""
    source = lines[(b.i // hold) % 4]
    return source if hold == 1 else stretch(source)[b.i % 2]


def held(chords: tuple, hold: int, times: int = 1) -> list[str]:
    return [c for c in chords for _ in range(hold)] * times


FILLS = ["K:1 R:1 G:1 R:1 S:1 R:1 G:1 G:1 K:1 R:1 S:1:70 S:1:80 S:1:90 S:1:100 S:1:115 S:1:130",
         "K:1 R:2 K:1 S:1 R:1 G:1 R:1 S:1:80 G:1 S:1:90 G:1 S:1:100 S:1:110 S:1:120 S:1:130",
         "K:1 R:1 G:1 K:1 S:1 R:2 G:1 K:1 G:1 S:1 R:1 S:1:90 S:1:105 S:1:120 R:1"]
ROLLS = ["R:8 G:1:50 G:1:60 G:1:70 G:1:80 G:1:90 G:1:100 S:1:70 S:1:100",
         "R:4 G:1:40 R:1 G:1:50 R:1 G:1:60 G:1:70 G:1:80 G:1:90 S:1:60 S:1:80 S:1:100 S:1:120"]
SHAKES = [dict(A="..x...x...x...x.", M="............x...", N=".......x......x."),
          dict(A="x.x.x.x.x.x.x.x.", M="....x.......x...", N=".........x....x."),
          dict(A="..x...x...x...x.", M="..........x.....", N="...x..x......x..")]


def start(idea: Idea, style: str, title: str, bpm: float, swing: float, level: float, echo: dict) -> Arrangement:
    bad = idea.problems()
    if bad:
        raise ValueError(f"the idea '{idea.id}': " + "; ".join(bad))
    native = style == "breakbeat"
    return Arrangement(idea.id if native else f"{idea.id}_{style}", idea.title if native else f"{idea.title} ({title})",
                       bpm=bpm, echo=echo, swing=swing, level=level)


# ---- breakbeat: the game's main style ----------------------------------------------------------------------------
def breakbeat(idea: Idea) -> dict:
    """64 bars: an opening on the chords' rhythm, the break and a long sub, the main section on the rolling sub
    with the tune, bass and drums alone, a breakdown in the other mood, and the main section again with more."""
    use = {"kick": "kick_deep", "snare": "snare_crisp", "bass": "bass_pluck", "melody": "lead_saw", **idea.sounds}
    kit = hifi.kit_name(use["kick"], use["snare"])
    a = start(idea, "breakbeat", "", idea.bpm, 0.06, 1.0, echo_at(idea.bpm))
    home = idea.chords[0]
    a.section("intro", [home] * 8)
    a.section("groove", list(idea.chords) * 2)
    a.section("main", list(idea.chords) * 4)
    a.section("alone", list(idea.chords) * 2)
    a.section("down", list(idea.turn) * 2)
    a.section("main2", list(idea.chords) * 4)
    fill, rise, shake = pick(idea, "fill", FILLS), pick(idea, "rise", ROLLS), pick(idea, "shake", SHAKES)

    def drums(b: Bar):
        if b.in_("down"):
            return rise if b.last else None
        if b.in_("intro"):
            return None if b.i < 4 else fill if b.last else lanes(K=idea.beat[b.i % 2]["K"])
        return fill if b.last else lanes(**idea.beat[b.i % 2])

    def hats(b: Bar):
        if b.in_("intro"):
            return lanes(h="..x...x...x...x.")
        if b.in_("down"):
            return None if b.last else lanes(h="x...x...x...x...")
        if b.in_("groove"):
            return lanes(H="X.x.X.x.X.x.X.x.") if b.i % 2 == 0 else lanes(H="X.x.X.x.X.x.X...", O="..............X.")
        if b.in_("main2"):
            return lanes(H="XoxoXoxoXoxoXoxo") if b.i % 2 == 0 else lanes(H="XoxoXoxoXoxoXo..", O="..............X.")
        return lanes(H="X.xoX.xoX.xoX.xo") if b.i % 2 == 0 else lanes(H="X.xoX.xoX.xoX...", O="..............X.")

    def shakes(b: Bar):
        if b.in_("main", "alone", "main2") or (b.in_("groove") and b.i >= 4):
            return lanes(A=shake["A"]) if b.in_("groove") else lanes(**shake)

    def claps(b: Bar):
        if b.in_("main2", "alone") and not b.last:
            return lanes(P="....x.......x...")

    def sub(b: Bar):
        note = low(b.chord)
        if b.in_("intro"):
            return f"{note}:16:60" if b.i >= 4 else None
        if b.in_("groove"):
            return f"{note}:8 R:2 {note}:2 R:4" if b.i % 2 == 0 else f"{note}:6 R:2 {note}:4 R:2 {up(note, 7 if midi(note) < midi('A1') else -5)}:2"
        if b.in_("down"):
            return f"{note}:16:70"
        return roll(note, idea.bass[b.i % 2])

    def bass(b: Bar):
        if b.in_("main", "alone", "main2"):       # the sub's line an octave up, so small speakers hear it
            return roll(up(low(b.chord)), idea.bass[b.i % 2])
        if b.in_("groove") and b.i >= 4:
            return roll(up(low(b.chord)), without(idea.bass[b.i % 2], tuple(range(1, 16, 2))))

    def keys(b: Bar):
        if b.in_("intro", "groove") or (b.in_("main") and b.i >= 8):
            return pat(idea.riff, voicing(b.chord))
        if b.in_("main2"):
            return pat(idea.riff, voicing(b.chord, 1))

    def pad(b: Bar):
        if b.in_("main2", "down") or (b.in_("main") and b.i >= 8) or (b.in_("intro") and b.i >= 4):
            return voicing(b.chord) + ":16"

    def warm(b: Bar):
        if b.in_("down", "intro"):
            return voicing(b.chord, 1) + ":16"

    def tune(b: Bar):
        if b.in_("main") and b.i >= 8:
            return line(idea.motif, b)
        if b.in_("main2"):
            return line(idea.answer if b.i < 8 else idea.motif, b)

    def bells(b: Bar):
        if b.in_("down"):
            return thin(line(idea.motif if b.i < 4 else idea.answer, b))
        if b.in_("main2") and b.i >= 8:
            return thin(line(idea.motif, b), 8)

    def mallets(b: Bar):
        if b.in_("alone") or (b.in_("down") and not b.last) or (b.in_("main2") and b.i >= 8):
            t = tones(chord_of(b.chord)[0] + "4", chord_of(b.chord)[1])[:3]
            return seq([t[0], t[2], up(t[0]), t[1], t[2], up(t[1]), up(t[0]), t[2]], 2)

    a.track(kit, drums, vol=0.8)
    a.track(kit, hats, vol=0.6)
    a.track(kit, shakes, vol=0.45)
    a.track(kit, claps, vol=0.3, verb=0.2)
    a.track("sub_round", sub, vol=0.6, duck=0.6, gate=0.98)
    a.track(use["bass"], bass, vol=0.3, duck=0.5)
    a.track("grand", keys, vol=0.3, pan=0.3, echo=0.3, verb=0.3)
    a.track("pad_saw", pad, vol=0.13, pan=-0.3, verb=0.4, gate=1)
    a.track("pad_warm", warm, vol=0.16, pan=0.2, verb=0.4, gate=1)
    a.track(use["melody"], tune, vol=0.22, echo=0.3, verb=0.3)
    a.track("glock", bells, vol=0.16, pan=-0.4, echo=0.5, verb=0.4)
    a.track("vibes", mallets, vol=0.2, pan=0.35, echo=0.4, verb=0.4)
    return a.build()


# ---- downtempo ---------------------------------------------------------------------------------------------------
def downtempo(idea: Idea) -> dict:
    """56 bars at about four fifths of the idea's tempo, swung: pads and the tune thinned on vibes, a lazy beat
    and a long sub, the tune whole over a slow bass, a breakdown, and the main section with the answer."""
    bpm = round(min(96, max(84, idea.bpm * 0.8)))
    a = start(idea, "downtempo", "Downtempo", bpm, 0.14, 1.0, echo_at(bpm, 3, fb=0.4, mix=0.3, tone=3200))
    a.section("intro", list(idea.chords) * 2)
    a.section("groove", list(idea.chords) * 2)
    a.section("main", list(idea.chords) * 4)
    a.section("down", list(idea.turn) * 2)
    a.section("main2", list(idea.chords) * 4)
    beat = pick(idea, "slow beat", [
        (dict(K="x.........x.....", S="....x.......x...", G=".......x........"), dict(K="x......x..x.....", S="....x.......x...", G="...............x")),
        (dict(K="x.....x.........", S="....x.......x...", G=".........x......"), dict(K="x.....x...x.....", S="....x.......x...", G=".......x.......x")),
        (dict(K="x..x......x.....", S="....x.......x...", G="..............x."), dict(K="x.........x..x..", S="....x.......x...", G=".......x........"))])
    fill, shake = pick(idea, "fill", FILLS), pick(idea, "shake", SHAKES)

    def drums(b: Bar):
        if b.in_("intro"):
            return fill if b.last else None
        if b.in_("down"):
            return pick(idea, "rise", ROLLS) if b.last else None
        return fill if b.last and b.in_("main", "main2") else lanes(**beat[b.i % 2])

    def hats(b: Bar):
        if b.in_("intro"):
            return lanes(h="....x.......x...") if b.i >= 4 else None
        if b.in_("down"):
            return None
        return lanes(H="X.o.x.o.X.o.x.o.") if b.i % 2 == 0 else lanes(H="X.o.x.o.X.o.x...", O="..............x.")

    def shakes(b: Bar):
        if b.in_("main", "main2"):
            return lanes(**shake)
        if b.in_("down") and not b.last:
            return lanes(A="..x...x...x...x.")

    def sub(b: Bar):
        note = low(b.chord)
        if b.in_("intro"):
            return None
        if b.in_("down"):
            return f"{note}:16:70"
        return f"{note}:10 R:2 {note}:2 R:2" if b.i % 2 == 0 else f"{note}:6 R:2 {note}:6 R:2"

    def bass(b: Bar):
        if b.in_("main", "main2"):
            return shaped(up(low(b.chord)), halve(idea.bass[b.i % 2]))

    def keys(b: Bar):
        if b.in_("groove", "main2") or (b.in_("main") and b.i >= 8):
            return pat(idea.riff, voicing(b.chord, 1))

    def warm(b: Bar):
        return voicing(b.chord) + ":16"

    def strings(b: Bar):
        if b.in_("down", "main2"):
            return voicing(b.chord, 2) + ":16"

    def tune(b: Bar):
        if b.in_("intro"):
            return thin(line(idea.motif, b)) if b.i >= 4 else None
        if b.in_("main"):
            return line(idea.motif, b) if b.i >= 4 else None
        if b.in_("main2"):
            return line(idea.answer if b.i < 8 else idea.motif, b)

    def bells(b: Bar):
        if b.in_("down"):
            return thin(line(idea.answer, b))
        if b.in_("groove") and b.i >= 4:
            return thin(line(idea.motif, b), 8)

    kit = "kit_real_fat"
    a.track(kit, drums, vol=0.75)
    a.track(kit, hats, vol=0.5)
    a.track(kit, shakes, vol=0.4)
    a.track("sub_round", sub, vol=0.6, duck=0.6, gate=0.98)
    a.track("bass_square", bass, vol=0.3, duck=0.5, gate=0.8)
    a.track("grand", keys, vol=0.26, pan=0.3, echo=0.35, verb=0.4)
    a.track("pad_warm", warm, vol=0.2, pan=-0.2, verb=0.5, gate=1)
    a.track("pad_saw", strings, vol=0.1, pan=0.3, verb=0.5, gate=1)
    a.track("vibes", tune, vol=0.3, echo=0.4, verb=0.4)
    a.track("glock", bells, vol=0.16, pan=-0.4, echo=0.5, verb=0.5)
    return a.build()


# ---- ambient -----------------------------------------------------------------------------------------------------
def ambient(idea: Idea) -> dict:
    """40 bars, slower again and with no drums: every chord lasts two bars and the tune is at half speed. A
    warm pad throughout; the sub, slow piano notes and the tune on vibes arrive in turn; bells answer; a soft
    shaker and hat keep time in the middle; it thins back to the pad."""
    bpm = round(min(80, max(68, idea.bpm * 0.66)))
    a = start(idea, "ambient", "Ambient", bpm, 0.0, 1.3, echo_at(bpm, 3, fb=0.5, mix=0.4, tone=2600))
    a.section("air", held(idea.chords, 2))
    a.section("tune", held(idea.chords, 2, 2))
    a.section("turn", held(idea.turn, 2))
    a.section("out", held(idea.chords, 2))

    def warm(b: Bar):
        return voicing(b.chord) + ":16"

    def strings(b: Bar):
        if b.in_("tune", "turn") and not (b.in_("tune") and b.i < 8):
            return voicing(b.chord, 2) + ":16:70"

    def sub(b: Bar):
        if b.in_("tune", "turn"):
            return f"{low(b.chord)}:16:70" if b.i % 2 == 0 else f"{low(b.chord)}:12:70 R:4"

    def tune(b: Bar):
        if b.in_("tune"):
            return line(idea.motif if b.i < 8 else idea.answer, b, 2)
        if b.in_("out"):
            return thin(line(idea.motif, b, 2), 8)

    def bells(b: Bar):
        if b.in_("turn"):
            return thin(line(idea.answer, b, 2))
        if b.in_("tune") and b.i >= 8 and b.i % 2:
            return thin(line(idea.motif, b, 2), 8)

    def piano(b: Bar):
        if b.in_("air") and b.i < 4:
            return None
        t = tones(chord_of(b.chord)[0] + "3", chord_of(b.chord)[1])[:3]
        notes = [t[0], t[2], up(t[1]), t[2]] if b.i % 2 == 0 else [t[1], t[2], up(t[0]), "R"]
        return " ".join(f"{n}:4:70" if n != "R" else "R:4" for n in notes)

    def shakes(b: Bar):
        if (b.in_("tune") and b.i >= 8) or b.in_("turn"):
            return lanes(A="..x...x...x...x.", h="x.......x.......")

    a.track("pad_warm", warm, vol=0.26, pan=-0.2, verb=0.6, gate=1)
    a.track("pad_saw", strings, vol=0.1, pan=0.3, verb=0.6, gate=1)
    a.track("sub_round", sub, vol=0.5, gate=1)
    a.track("vibes", tune, vol=0.32, echo=0.5, verb=0.5)
    a.track("glock", bells, vol=0.16, pan=-0.4, echo=0.6, verb=0.6)
    a.track("grand", piano, vol=0.2, pan=0.3, echo=0.4, verb=0.6, gate=1)
    a.track("kit_real_fat", shakes, vol=0.2, verb=0.4)
    return a.build()


# ---- progressive -------------------------------------------------------------------------------------------------
def progressive(idea: Idea) -> dict:
    """72 bars near 124 BPM on a steady kick: drums alone, the bass, the chords and an arpeggio, a 16-bar
    breakdown where the tune is first heard whole on the piano, the return with the tune on the lead, and eight
    bars of kick and bass that lead back to the start."""
    bpm = 122 + zlib.crc32(idea.id.encode()) % 5
    a = start(idea, "progressive", "Progressive", bpm, 0.0, 1.1, echo_at(bpm, 3, fb=0.4))
    a.section("intro", [idea.chords[0]] * 8)
    a.section("build", list(idea.chords) * 2)
    a.section("main", list(idea.chords) * 4)
    a.section("down", list(idea.turn) * 2 + list(idea.chords) * 2)
    a.section("main2", list(idea.chords) * 4)
    a.section("out", list(idea.chords) * 2)
    shake = pick(idea, "shake", SHAKES)

    def drums(b: Bar):
        if b.in_("down"):
            return "R:8 S:1:40 S:1:50 S:1:60 S:1:70 S:1:80 S:1:95 S:1:110 S:1:125" if b.last else None
        four = "x...x...x...x..."
        if b.in_("intro", "out"):
            return lanes(K=four)
        return lanes(K="x...x...x...x.x.", S="....x.......x...") if b.last else lanes(K=four, S="....x.......x...")

    def hats(b: Bar):
        if b.in_("intro"):
            return lanes(h="..x...x...x...x.") if b.i >= 4 else None
        if b.in_("down"):
            return lanes(h="x.x.x.x.x.x.x.x.") if b.i >= 8 else None
        if b.in_("main2") and b.i >= 8:
            return lanes(O="..x...x...x...x.", H="x..xx..xx..xx..x")
        return lanes(O="..x...x...x...x.") if b.in_("build", "out") else lanes(O="..x...x...x...x.", h="x...x...x...x...")

    def shakes(b: Bar):
        if b.in_("main", "main2", "out") or (b.in_("build") and b.i >= 4) or (b.in_("down") and b.i >= 12):
            return lanes(A="x.x.x.x.x.x.x.x.") if b.in_("down", "build") else lanes(**shake)

    def sub(b: Bar):
        note = low(b.chord)
        if b.in_("intro"):
            return None
        if b.in_("down"):
            return f"{note}:16:70" if b.i >= 4 else None
        return pat("..x-..x-..x-..x-", note)              # between the kicks

    def bass(b: Bar):
        if b.in_("down") or (b.in_("intro") and b.i < 4):
            return None
        return roll(up(low(b.chord)), without(idea.bass[b.i % 2], (0, 4, 8, 12)))

    def keys(b: Bar):
        if b.in_("main2") or (b.in_("main") and b.i >= 8):
            return pat(idea.riff, voicing(b.chord, 1))
        if b.in_("down"):
            return line(idea.motif if b.i % 8 < 4 else idea.answer, b) if b.i >= 4 else None

    def pad(b: Bar):
        if b.in_("build", "main", "down", "main2"):
            return voicing(b.chord) + ":16"

    def warm(b: Bar):
        if b.in_("down", "out", "intro"):
            return voicing(b.chord, 1) + ":16"

    def arp(b: Bar):
        if b.in_("main", "main2") or (b.in_("down") and b.i >= 8):
            t = tones(chord_of(b.chord)[0] + "4", chord_of(b.chord)[1])[:3]
            order = pick(idea, "arp", [[0, 1, 2, 3, 2, 1], [0, 2, 1, 3, 1, 2], [3, 2, 1, 0, 1, 2]])
            ring = t + [up(t[0])]
            return seq([ring[order[i % len(order)]] for i in range(BAR)])

    def tune(b: Bar):
        if b.in_("main2"):
            return line(idea.motif if b.i < 8 else idea.answer, b)

    def bells(b: Bar):
        if (b.in_("main") and b.i >= 8) or (b.in_("main2") and b.i >= 8):
            return thin(line(idea.motif, b))
        if b.in_("down") and b.i < 8:
            return thin(line(idea.answer, b), 8)

    kit = "kit_deep_clap"
    a.track(kit, drums, vol=0.8)
    a.track(kit, hats, vol=0.45)
    a.track(kit, shakes, vol=0.4)
    a.track("sub_round", sub, vol=0.55, duck=0.7, gate=0.98)
    a.track("bass_pluck", bass, vol=0.34, duck=0.6)
    a.track("grand", keys, vol=0.28, pan=0.3, echo=0.35, verb=0.35)
    a.track("pad_saw", pad, vol=0.13, pan=-0.3, verb=0.5, gate=1)
    a.track("pad_warm", warm, vol=0.18, pan=0.2, verb=0.5, gate=1)
    a.track("lead_soft", arp, vol=0.09, pan=-0.35, echo=0.5, verb=0.3, gate=0.6)
    a.track("lead_saw", tune, vol=0.2, echo=0.35, verb=0.3)
    a.track("glock", bells, vol=0.15, pan=0.4, echo=0.5, verb=0.4)
    return a.build()


# ---- drum and bass -----------------------------------------------------------------------------------------------
def dnb(idea: Idea) -> dict:
    """96 bars at 172 BPM; every chord lasts two bars and the tune is at half speed, so it is sung at the
    speed of the breakbeat song while the drums run twice as fast. Pads and the tune, the drop on a two-step
    break with a long moving sub, a breakdown, and the drop again with the answer on the lead."""
    bpm = 172
    a = start(idea, "dnb", "Drum and bass", bpm, 0.0, 1.05, echo_at(bpm, 3))
    a.section("intro", held(idea.chords, 2, 2))
    a.section("drop", held(idea.chords, 2, 4))
    a.section("down", held(idea.turn, 2, 2))
    a.section("drop2", held(idea.chords, 2, 4))
    beat = pick(idea, "fast beat", [
        (dict(K="x.........x.....", S="....x.......x...", G=".......x.x......"), dict(K="x.........x.....", S="....x.......x...", G=".......x.....x.x")),
        (dict(K="x.....x...x.....", S="....x.......x...", G=".........x......"), dict(K="x.........xx....", S="....x.......x...", G="......x........x")),
        (dict(K="x.........x.....", S="....x.......x...", G="..x....x.x......"), dict(K="x..x......x.....", S="....x.......x...", G=".........x.....x"))])
    fill, rise, shake = pick(idea, "fill", FILLS), pick(idea, "rise", ROLLS), pick(idea, "shake", SHAKES)

    def drums(b: Bar):
        if b.in_("intro", "down"):
            return rise if b.last else None
        return fill if b.i % 16 == 15 else lanes(**beat[b.i % 2])

    def hats(b: Bar):
        if b.in_("intro"):
            return lanes(h="x.x.x.x.x.x.x.x.") if b.i >= 8 else None
        if b.in_("down"):
            return lanes(h="x...x...x...x...")
        return lanes(H="X.x.X.x.X.x.X.x.") if b.i % 4 != 3 else lanes(H="X.x.X.x.X.x.X...", O="..............X.")

    def shakes(b: Bar):
        if b.in_("drop", "drop2"):
            return lanes(A="x.xxx.xxx.xxx.xx") if b.in_("drop") and b.i < 16 else lanes(A="x.x.x.x.x.x.x.x.", M=shake["M"], N=shake["N"])
        if b.in_("down") and b.i >= 8:
            return lanes(A="x.x.x.x.x.x.x.x.")

    def sub(b: Bar):
        note = low(b.chord)
        if b.in_("intro"):
            return f"{note}:16:60" if b.i >= 8 else None
        if b.in_("down"):
            return f"{note}:16:70"
        return shaped(note, halve(idea.bass[b.i % 2]))

    def bass(b: Bar):
        if b.in_("drop2") or (b.in_("drop") and b.i >= 16):
            return shaped(up(low(b.chord)), halve(idea.bass[b.i % 2]))

    def keys(b: Bar):
        if b.in_("drop", "drop2"):
            return pat(idea.riff, voicing(b.chord, 1)) if b.i % 2 == 0 else None
        if b.in_("intro"):
            return line(idea.motif, b, 2)

    def pad(b: Bar):
        return voicing(b.chord) + ":16"

    def warm(b: Bar):
        if b.in_("intro", "down"):
            return voicing(b.chord, 1) + ":16"

    def tune(b: Bar):
        if b.in_("drop") and b.i >= 16:
            return line(idea.motif, b, 2)
        if b.in_("drop2"):
            return line(idea.answer if b.i < 16 else idea.motif, b, 2)

    def bells(b: Bar):
        if b.in_("down"):
            return thin(line(idea.answer, b, 2))
        if b.in_("drop2") and b.i >= 16:
            return thin(line(idea.motif, b, 2), 8)

    def mallets(b: Bar):
        if b.in_("drop2") and b.i >= 16:
            t = tones(chord_of(b.chord)[0] + "4", chord_of(b.chord)[1])[:3]
            return seq([t[0], t[2], up(t[0]), t[1]] if b.i % 2 == 0 else [t[2], up(t[1]), up(t[0]), t[2]], 4)

    kit = "kit_real_crisp"
    a.track(kit, drums, vol=0.8)
    a.track(kit, hats, vol=0.5)
    a.track(kit, shakes, vol=0.36)
    a.track("sub_round", sub, vol=0.6, duck=0.6, gate=0.98)
    a.track("bass_fm", bass, vol=0.22, duck=0.5, gate=0.8)
    a.track("grand", keys, vol=0.28, pan=0.3, echo=0.3, verb=0.35)
    a.track("pad_saw", pad, vol=0.12, pan=-0.3, verb=0.5, gate=1)
    a.track("pad_warm", warm, vol=0.18, pan=0.2, verb=0.5, gate=1)
    a.track("lead_saw", tune, vol=0.2, echo=0.3, verb=0.3)
    a.track("glock", bells, vol=0.15, pan=-0.4, echo=0.5, verb=0.4)
    a.track("vibes", mallets, vol=0.2, pan=0.35, echo=0.4, verb=0.4)
    return a.build()


STYLES = {"breakbeat": breakbeat, "downtempo": downtempo, "ambient": ambient, "progressive": progressive, "dnb": dnb}


def versions(idea: Idea, styles: list[str] | None = None) -> list[dict]:
    """The idea's breakbeat song, then the versions asked for (all four when none is named)."""
    return [breakbeat(idea)] + [STYLES[s](idea) for s in (styles or list(STYLES)[1:])]
