"""A song idea, and the styles that turn one into a song. Used by the arrangement files.

An Idea is what makes a song that song: its home note, its chords, a four-bar tune and its answer, the shape of
its bass, the rhythm of its chords and its own drum break. A style is everything else: tempo, beat, which
instruments, how the layers arrive and leave. Any idea plays in any style, so the game can have a new song for
every place (a new idea) with one feel (the same styles), and any song in another mood (another style):

    breakbeat     the game's main style, after the owner's five training tracks: 104 to 121 BPM, a syncopated
                  break, a rolling sub, a breakdown and a return (docs/research/acen-study.md)
    downtempo     the same idea slow and loose, about four fifths of its tempo
    ambient       no drums: pads, the tune at half speed on mallets, a soft sub
    progressive   a steady four-to-the-bar kick near 124 BPM, long builds, one long bridge
    trance        128 BPM melodic trance: steady kick, offbeat bass, sweeping chords that pump
    techno        130 BPM melodic techno: a long heavy kick, a rolling bass, a figure made of the tune's notes
    dnb           drum and bass at 160 BPM: a two-step beat, the tune at half speed over it

What the owner asked of every style with drums (docs/decisions.md, 2026-12-03): a solid beat from the first bar;
a simple melody first, chords and harmony later; each drum track minimal, the depth coming from the tracks
together, closer to a dance record than a live drummer (no fills, no rolls: a section ends by the drums
stopping for half a bar); no drums in the bridge; chords on a sweeping synth, never piano stabs.

    from styles import *
    IDEA = Idea(id="my_song", title="My song", home="A", minor=True, bpm=108, ...)
    def songs():
        return versions(IDEA)                  # the idea in the four styles in use: ambient, progressive, trance, techno
        # or versions(IDEA, ["breakbeat", "ambient"]): only the styles the owner has not scrapped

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

__all__ = ["Idea", "versions", "breakbeat", "downtempo", "ambient", "progressive", "trance", "techno", "dnb", "STYLES"]

REFERENCE_HOMES = ("F#", "F", "A#")       # the training tracks' home notes: a new song uses another
CHORD = re.compile(r"^([A-G]#?)(maj7|sus4|sus2|m7|m|7|)$")
KINDS = {"": "maj", "m": "min", "7": "7", "m7": "m7", "maj7": "maj7", "sus4": "sus4", "sus2": "sus2"}
SOUNDS = {"kick": "Kick drum", "snare": "Snare drum", "bass": "Moving bass", "melody": "Melody", "answer": "Melody", "figure": "Melody"}
USUAL = {"air": 0.3}              # where the owner's mixes put a track, time after time (2026-12-03): a new song starts there
USUAL_TUNE = 0.7                  # the same for a tune that is not on the piano
USUAL_BY_STYLE = {"techno": {"hats": 1.4}}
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
    riff: str                    # a chord rhythm, one bar (compose.pat), for plucked chords: "..x..x....x..x.."
    beat: tuple                  # its beat, two bars of kick and snare: (dict(K=..., S=...), dict(...))
    sounds: dict = field(default_factory=dict)      # its instruments, by part: kick and snare (the breakbeat song's second
                                 # kit), bass, melody (the tune), answer (the line that answers it: bells unless
                                 # named), figure (the repeating notes: mallets unless named). "dnb/answer" names
                                 # a part for one style only. Songs that share every instrument sound alike.
    trick: bool = False          # the Acen piano trick: the piano walks the tune, then plays it in chords (and, in
                                 # the breakbeat song, the last eight bars change key). Not for every song.
    mix: dict = field(default_factory=dict)         # the owner's mix, a style at a time: {"breakbeat": {"shakes": 0.5, "claps": 0}}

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
        if len(self.beat) != 2 or not all(set(b) == {"K", "S"} and all(re.fullmatch(r"[x.]{16}", v) for v in b.values()) for b in self.beat):
            out.append("beat must be two bars, each a dict of a K and an S lane of 16 x or .")
        elif not all(b["S"][4] == "x" and b["S"][12] == "x" and b["K"][0] == "x" for b in self.beat):
            out.append("a beat has its kick on step 1 and its snare on steps 5 and 13")
        elif any(b["K"].count("x") > 4 or b["S"].count("x") > 3 for b in self.beat):
            out.append("a beat is minimal: four kicks and three snares a bar at most")
        for key, value in self.sounds.items():
            style, _, part = key.rpartition("/")
            if part not in SOUNDS or (style and style not in STYLES) or value not in hifi.APPROVED[SOUNDS[part]]:
                out.append(f"sounds['{key}'] = '{value}': choose from {hifi.APPROVED.get(SOUNDS.get(part, ''), sorted(SOUNDS))}")
        for style, levels in self.mix.items():
            if style not in STYLES or not isinstance(levels, dict) or not all(isinstance(v, (int, float)) and 0 <= v <= 4 for v in levels.values()):
                out.append(f"mix['{style}'] must be a style's name and its tracks' levels, each from 0 to 4")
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


SHAKES = [dict(A="..x...x...x...x.", N=".......x......x."),
          dict(A="x.x.x.x.x.x.x.x.", N=".........x....x."),
          dict(A="..x...x...x...x.", N="...x.........x..")]
BACKBEAT = "....x.......x..."
OFFBEAT = "..x...x...x...x."
BREAK_PITCH = -3       # semitones: a break recorded fast and played slow, which is what makes it dark and deep


def voice(idea: Idea, style: str, part: str, usual: str, shared: bool = True) -> str:
    """The instrument an idea gives a part in a style: what it names for that style, or for every style, or the
    style's usual one."""
    return idea.sounds.get(f"{style}/{part}", idea.sounds.get(part, usual) if shared else usual)


def label(part: str, inst: str, usual: str, usual_name: str) -> str:
    """A track's name on the mixing page: the style's usual name while it plays the usual instrument, and one
    that says what it is when an idea changed it ("answer_piano")."""
    return usual_name if inst == usual else f"{part}_{'piano' if inst == 'grand' else inst}"


def start(idea: Idea, style: str, title: str, bpm: float, swing: float, level: float, echo: dict, tune: str = "grand") -> Arrangement:
    """`tune` is the instrument the tune is on: the owner turns every tune down but the piano's."""
    bad = idea.problems()
    if bad:
        raise ValueError(f"the idea '{idea.id}': " + "; ".join(bad))
    native = style == "breakbeat"
    a = Arrangement(idea.id if native else f"{idea.id}_{style}", idea.title if native else f"{idea.title} ({title})",
                    bpm=bpm, echo=echo, swing=swing, level=level)
    a.mix = dict(idea.mix.get(style, {}))
    a.usual = {**USUAL, **({} if tune == "grand" else {"tune": USUAL_TUNE}), **USUAL_BY_STYLE.get(style, {})}
    return a


def moved(symbol: str, semitones: int) -> str:
    """A chord symbol in another key."""
    root, _ = chord_of(symbol)
    return up(root + "4", semitones)[:-1] + symbol[len(root):]


def harmonised(text: str, symbol: str) -> str:
    """A line with the chord under every note: the tune stays on top and the two chord notes nearest below it are
    added. The Acen piano trick's second step (the owner, 2026-12-03): chords that complement a melody, never
    chords by themselves."""
    root, kind = chord_of(symbol)
    classes = [midi(n) % 12 for n in tones(root + "4", kind)[:3]]
    out = []
    for head, steps, loud in parts(text):
        if head != "R":
            top = midi(head)
            under = [m for m in range(top - 1, top - 13, -1) if m % 12 in classes][:2]
            head = "+".join(name(m) for m in sorted(under) + [top])
        out.append((head, steps, loud))
    return join(out)


def add_piano(a: Arrangement, idea: Idea, walk, chorded, hold: int = 1) -> None:
    """The piano trick for a style, if the idea asks for it: `walk` and `chorded` say in which bars the piano
    plays the tune in single notes and in which with the chord under every note."""
    def piano(b: Bar):
        if walk(b):
            return line(idea.motif, b, hold)
        if chorded(b):
            return harmonised(line(idea.motif, b, hold), b.chord)
    if idea.trick:
        a.track("grand", piano, vol=0.24, pan=0.25, echo=0.3, verb=0.4)


def half(lane: str) -> str:
    """A drum lane that stops halfway through the bar: how a section's last bar makes room for the next."""
    return lane[:8] + "." * 8


def arpeggio(symbol: str, b: Bar) -> str:
    t = tones(chord_of(symbol)[0] + "4", chord_of(symbol)[1])[:3]
    return seq([t[0], t[2], up(t[0]), t[1], t[2], up(t[1]), up(t[0]), t[2]] if b.i % 2 == 0 else [t[1], t[2], up(t[1]), t[0], t[2], up(t[0]), up(t[1]), t[2]], 2)


# ---- breakbeat: the game's main style ----------------------------------------------------------------------------
# The second drum rhythm (the owner, 2026-12-03): "a very different rhythm to the original", as loud as the
# first, and the two "must line up perfectly". The first rhythm has its snare on beats 2 and 4, so none of these
# does: half time (the snare on beat 3), a pushed snare (before beats 2... 3 and 1), and two more. Every hit is on
# an eighth note, so it lines up at drum and bass speed too.
RHYTHM_TWO = [("x.....x.........", "........x......."), ("x.......x.x.....", "......x.......x."),
              ("x...........x...", "........x.x....."), ("x.........x.....", "........x.....x.")]
HATS_TWO = "..xx..xx..xx..xx"         # the second rhythm's hat: pairs, where the first rhythm's is steady
LIFT = 2                          # semitones the breakbeat song's last eight bars rise: its change of key
OPENING = {0, 1, 2, 3, -1}        # bars where only kick and bass play: the first four and the last (compose.Arrangement.only)
LOOP = {0, 1, 2, 3, -4, -3, -2, -1}     # the same for a song that ends on the four bars it starts with


def flams(first: tuple, second: tuple) -> int:
    """How many hits of a second rhythm fall a sixteenth before or after the same drum of the first without
    falling on it: two kicks or two snares that close sound like two records out of time."""
    count = 0
    for bar in first:
        for mine, theirs in ((second[0], bar["K"]), (second[1], bar["S"])):
            hits = {i for i, ch in enumerate(theirs) if ch != "."}
            count += sum(1 for i, ch in enumerate(mine) if ch != "." and i not in hits and ({(i - 1) % 16, (i + 1) % 16} & hits))
    return count


def second_rhythm(idea: Idea, first: tuple) -> tuple:
    """The idea's second rhythm: one of RHYTHM_TWO that lines up with its first, a different one for different ideas."""
    turn = zlib.crc32(f"{idea.id}/second rhythm".encode()) % len(RHYTHM_TWO)
    return min(RHYTHM_TWO[turn:] + RHYTHM_TWO[:turn], key=lambda second: flams(first, second))


def breakbeat(idea: Idea) -> dict:
    """64 bars, with two drum rhythms on two kits (the owner, 2026-12-03). It opens with the kick and the bass
    already in full swing, four bars, and ends on the same four bars, so the loop's end is its start. Then the
    first rhythm (the idea's own beat on the break kit) with the tune said simply; the second rhythm (a very
    different pattern on a recorded kit, as loud as the first) blends in; both through the main section, with the
    whole tune and then the chords; a bridge with no drums; the second rhythm back alone while the piano walks the
    tune in single notes; both rhythms again with the piano playing the same phrase in chords; then everything
    lifts a tone to a new key (the piano and the key change only when the idea asks for the trick). All drums
    are played three semitones down."""
    use = {part: voice(idea, "breakbeat", part, usual) for part, usual in
           (("kick", "kick_deep"), ("snare", "snare_crisp"), ("bass", "bass_pluck"), ("melody", "lead_soft"), ("answer", "glock"), ("figure", "vibes"))}
    one, two = "kit_dnb_dnb", hifi.kit_name(use["kick"], use["snare"])
    a = start(idea, "breakbeat", "", idea.bpm, 0.06, 0.85, echo_at(idea.bpm), use["melody"])
    a.section("start", list(idea.chords) * 2)
    a.section("roll", list(idea.chords))
    a.section("main", list(idea.chords) * 4)
    a.section("bridge", list(idea.turn) * 2)
    a.section("back", list(idea.chords) * 2)
    a.section("main2", list(idea.chords) * 2)
    lift = LIFT if idea.trick else 0
    a.section("lift", [moved(c, lift) for c in idea.chords] * 2)
    a.section("out", list(idea.chords))
    a.only(LOOP, {"kick", "sub", "bass"})
    shake = pick(idea, "shake", SHAKES)
    second = second_rhythm(idea, idea.beat)

    def first(b: Bar) -> bool:
        return b.in_("start", "roll", "main", "main2", "lift", "out")

    def both(b: Bar) -> bool:
        return b.in_("roll", "main", "back", "main2", "lift")

    def tuned(lines: tuple, b: Bar) -> str:       # the tune's bar, in the key of the bar
        return shift(line(lines, b), lift) if b.in_("lift") else line(lines, b)

    def leaving(b: Bar) -> bool:              # the bar before the bridge: the drums stop halfway
        return b.last and b.in_("main")

    def kick(b: Bar):
        if first(b):
            k = idea.beat[b.i % 2]["K"]
            return lanes(K=half(k) if leaving(b) else k)

    def snare(b: Bar):
        if first(b):
            s = idea.beat[b.i % 2]["S"]
            return lanes(S=half(s) if leaving(b) else s)

    def hats(b: Bar):
        if first(b):
            return lanes(D=OFFBEAT) if b.in_("start", "roll") else lanes(D="X.x.X.x.X.x.X.x.")

    def kick2(b: Bar):
        if both(b):
            return lanes(K=half(second[0]) if leaving(b) else second[0])

    def snare2(b: Bar):
        if both(b) and not b.in_("roll"):
            return lanes(S=half(second[1]) if leaving(b) else second[1])

    def hats2(b: Bar):
        if both(b):
            return lanes(H=half(HATS_TWO) if leaving(b) else HATS_TWO)

    def shakes(b: Bar):
        if b.in_("main", "main2", "lift"):
            return lanes(A=shake["A"])

    def congas(b: Bar):
        if b.in_("main2", "lift") or (b.in_("main") and b.i >= 8):
            return lanes(N=shake["N"])

    def claps(b: Bar):
        if b.in_("main2", "lift") or (b.in_("main") and b.i >= 8 and not leaving(b)):
            return lanes(P=BACKBEAT)

    def sub(b: Bar):
        note = low(b.chord)
        if b.in_("bridge"):
            return f"{note}:16:70"
        return roll(note, idea.bass[b.i % 2])           # in full swing from the first bar

    def bass(b: Bar):
        if not b.in_("bridge"):                          # the sub's line an octave up, so small speakers hear it
            return roll(up(low(b.chord)), idea.bass[b.i % 2])

    def tune(b: Bar):
        if b.in_("start", "roll"):
            return thin(line(idea.motif, b))
        if b.in_("main"):
            return line(idea.motif, b)
        if b.in_("main2", "lift"):
            return tuned(idea.answer if b.in_("main2") else idea.motif, b)

    def piano(b: Bar):
        """The Acen piano trick: the tune walked in single notes (the bridge's second half and the bars after
        it), then the same phrase with the chord under every note, then the phrase again in the new key."""
        if (b.in_("bridge") and b.i >= 4) or b.in_("back"):
            return line(idea.motif, b)
        if b.in_("main2", "lift"):
            return harmonised(tuned(idea.motif, b), b.chord)

    def chords(b: Bar):
        if b.in_("main", "main2", "lift", "bridge"):
            return voicing(b.chord) + ":16"

    def warm(b: Bar):
        if b.in_("bridge", "back", "lift") or (b.in_("main") and b.i >= 8):
            return voicing(b.chord, 1) + ":16"

    def air(b: Bar):
        if b.in_("bridge", "start"):
            return f"{up(low(b.chord), 36)}:16"

    def choir(b: Bar):
        if (b.in_("bridge") and b.i >= 4) or b.in_("lift"):
            return "+".join(voicing(b.chord, 1, 4).split("+")[:2]) + ":16"

    def bells(b: Bar):
        if b.in_("bridge"):
            return thin(line(idea.motif if b.i < 4 else idea.answer, b))
        if b.in_("lift"):
            return thin(tuned(idea.answer, b), 8)

    def mallets(b: Bar):
        if b.in_("back", "lift"):
            return arpeggio(b.chord, b)

    for fn, vol in ((kick, 0.8), (snare, 0.7), (hats, 0.45)):
        a.track(one, fn, vol=vol, pitch=BREAK_PITCH)
    for fn, vol in ((kick2, 0.7), (snare2, 0.7), (hats2, 0.4), (shakes, 0.2), (congas, 0.35)):
        a.track(two, fn, vol=vol, pitch=BREAK_PITCH)
    a.track(two, claps, vol=0.25, verb=0.2, pitch=BREAK_PITCH)
    a.track("sub_round", sub, vol=0.6, duck=0.6, gate=0.98)
    a.track(use["bass"], bass, vol=0.3, duck=0.5)
    a.track(use["melody"], tune, vol=0.2, echo=0.3, verb=0.3)
    if idea.trick:
        a.track("grand", piano, vol=0.24, pan=0.25, echo=0.3, verb=0.4)
    a.track("sweep_soft", chords, vol=0.34, pan=-0.2, verb=0.4, gate=1)
    a.track("pad_warm", warm, vol=0.16, pan=0.2, verb=0.4, gate=1)
    a.track("air", air, vol=0.12, verb=0.5, gate=1)
    a.track("choir_ah", choir, vol=0.1, pan=-0.15, verb=0.6, gate=1)
    a.track(use["answer"], bells, name=label("answer", use["answer"], "glock", "bells"), vol=0.16, pan=-0.4, echo=0.5, verb=0.4)
    a.track(use["figure"], mallets, name=label("figure", use["figure"], "vibes", "mallets"), vol=0.2, pan=0.35, echo=0.4, verb=0.4)
    return a.build()


# ---- downtempo ---------------------------------------------------------------------------------------------------
def downtempo(idea: Idea) -> dict:
    """56 bars at about four fifths of the idea's tempo, swung. A slow beat, the sub and the tune thinned on
    vibes from the first bar; the bass and a dark sweeping chord; the whole tune; a bridge with no drums; the
    main section with the answer; eight bars of beat and bass to turn."""
    bpm = round(min(96, max(84, idea.bpm * 0.8)))
    lead, answer = voice(idea, "downtempo", "melody", "vibes", shared=False), voice(idea, "downtempo", "answer", "glock")
    a = start(idea, "downtempo", "Downtempo", bpm, 0.14, 1.0, echo_at(bpm, 3, fb=0.4, mix=0.3, tone=3200), lead)
    a.section("start", list(idea.chords) * 2)
    a.section("main", list(idea.chords) * 4)
    a.section("bridge", list(idea.turn) * 2)
    a.section("main2", list(idea.chords) * 4)
    a.section("out", list(idea.chords) * 2)
    a.only(OPENING, {"kick", "sub"})
    kicks = pick(idea, "slow beat", [("x.........x.....", "x......x..x....."), ("x.....x.........", "x.....x...x....."), ("x..x......x.....", "x.........x..x..")])
    shake = pick(idea, "shake", SHAKES)

    def kick(b: Bar):
        if not b.in_("bridge"):
            return lanes(K=half(kicks[b.i % 2]) if b.last and b.in_("main") else kicks[b.i % 2])

    def snare(b: Bar):
        if not b.in_("bridge"):
            return lanes(S=half(BACKBEAT) if b.last and b.in_("main") else BACKBEAT)

    def hats(b: Bar):
        if b.in_("bridge"):
            return None
        return lanes(H=OFFBEAT) if b.in_("start", "out") else lanes(H="X.o.x.o.X.o.x.o.")

    def shakes(b: Bar):
        if b.in_("main2") or (b.in_("main") and b.i >= 8):
            return lanes(A=shake["A"])

    def sub(b: Bar):
        note = low(b.chord)
        if b.in_("bridge"):
            return f"{note}:16:70"
        return f"{note}:10 R:2 {note}:2 R:2" if b.i % 2 == 0 else f"{note}:6 R:2 {note}:6 R:2"

    def bass(b: Bar):
        if b.in_("main", "main2", "out"):
            return shaped(up(low(b.chord)), halve(idea.bass[b.i % 2]))

    def chords(b: Bar):
        if b.in_("main", "bridge", "main2"):
            return voicing(b.chord) + ":16"

    def warm(b: Bar):
        if b.in_("bridge", "out") or (b.in_("main2") and b.i >= 8):
            return voicing(b.chord, 1) + ":16"

    def tune(b: Bar):
        if b.in_("start"):
            return thin(line(idea.motif, b))
        if b.in_("main"):
            return thin(line(idea.motif, b)) if b.i < 8 else line(idea.motif, b)
        if b.in_("main2"):
            return line(idea.answer if b.i < 8 else idea.motif, b)
        if b.in_("out"):
            return thin(line(idea.motif, b), 8)

    def bells(b: Bar):
        if b.in_("bridge"):
            return thin(line(idea.answer, b))

    add_piano(a, idea, lambda b: b.in_("bridge"), lambda b: b.in_("main2") and b.i >= 8)
    kit = "kit_real_fat"
    for fn, vol in ((kick, 0.75), (snare, 0.65), (hats, 0.45), (shakes, 0.35)):
        a.track(kit, fn, vol=vol, pitch=-3)
    a.track("sub_round", sub, vol=0.6, duck=0.6, gate=0.98)
    a.track("bass_square", bass, vol=0.3, duck=0.5, gate=0.8)
    a.track("sweep_soft", chords, vol=0.2, pan=-0.2, verb=0.5, gate=1)
    a.track("pad_warm", warm, vol=0.16, pan=0.3, verb=0.5, gate=1)
    a.track(lead, tune, vol=0.3, echo=0.4, verb=0.4)
    a.track(answer, bells, name=label("answer", answer, "glock", "bells"), vol=0.16, pan=-0.4, echo=0.5, verb=0.5)
    return a.build()


# ---- ambient -----------------------------------------------------------------------------------------------------
def ambient(idea: Idea) -> dict:
    """40 bars, slower again and with no drums: every chord lasts two bars and the tune is at half speed. A
    warm pad throughout; the sub, slow piano notes and the tune on vibes arrive in turn; bells answer; a soft
    shaker and hat keep time in the middle; it thins back to the pad."""
    bpm = round(min(80, max(68, idea.bpm * 0.66)))
    lead, answer = voice(idea, "ambient", "melody", "vibes", shared=False), voice(idea, "ambient", "answer", "glock")
    a = start(idea, "ambient", "Ambient", bpm, 0.0, 1.3, echo_at(bpm, 3, fb=0.5, mix=0.4, tone=2600), lead)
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
    a.track(lead, tune, vol=0.32, echo=0.5, verb=0.5)
    a.track(answer, bells, name=label("answer", answer, "glock", "bells"), vol=0.16, pan=-0.4, echo=0.6, verb=0.6)
    a.track("grand", piano, vol=0.2, pan=0.3, echo=0.4, verb=0.6, gate=1)
    a.track("kit_real_fat", shakes, vol=0.2, verb=0.4)
    return a.build()


# ---- the two steady-kick styles ----------------------------------------------------------------------------------
FOUR = "x...x...x...x..."


def offbeat_bass(shape: str) -> str:
    """The idea's bass shape with the kick's steps left out and its rests filled: three notes after every kick."""
    return "".join("." if i % 4 == 0 else ("L" if ch == "." else ch) for i, ch in enumerate(shape))


def riff_notes(riff: str, symbol: str) -> str:
    """The chord's notes one at a time on a rhythm: each hit of the riff takes the next note, up and back."""
    t = tones(chord_of(symbol)[0] + "4", chord_of(symbol)[1])[:3]
    ring = [t[0], t[2], up(t[0]), t[1], up(t[1]), t[2]]
    out, hit = [], 0
    for head, steps, loud in parts(pat(riff, "X0")):
        out.append((head if head == "R" else ring[hit % len(ring)], steps, loud))
        hit += head != "R"
    return join(out)


def progressive(idea: Idea) -> dict:
    """72 bars near 124 BPM on a steady kick: kick and a tight hat, the bass, the clap and an arpeggio, a
    sweeping chord, a 16-bar bridge where the tune is first heard whole on the piano, the return with the tune
    on the soft lead, and eight bars of kick and bass that lead back to the start."""
    bpm = 122 + zlib.crc32(idea.id.encode()) % 5
    lead, answer, figure = (voice(idea, "progressive", part, usual) for part, usual in (("melody", "lead_soft"), ("answer", "glock"), ("figure", "lead_soft")))
    a = start(idea, "progressive", "Progressive", bpm, 0.0, 1.1, echo_at(bpm, 3, fb=0.4), lead)
    a.section("start", [idea.chords[0]] * 8)
    a.section("build", list(idea.chords) * 2)
    a.section("main", list(idea.chords) * 4)
    a.section("bridge", list(idea.turn) * 2 + list(idea.chords) * 2)
    a.section("main2", list(idea.chords) * 4)
    a.section("out", list(idea.chords) * 2)
    a.only(OPENING, {"kick", "sub", "bass"})
    shake = pick(idea, "shake", SHAKES)

    def kick(b: Bar):
        if not b.in_("bridge"):
            return lanes(K=half(FOUR) if b.last and b.in_("main") else FOUR)

    def snare(b: Bar):
        if b.in_("main", "main2") or (b.in_("build") and b.i >= 4):
            return lanes(S=BACKBEAT)

    def hats(b: Bar):                       # one tight closed hat between the kicks; an open one only to end a phrase
        if b.in_("bridge"):
            return lanes(J="x.x.x.x.x.x.x.x.") if b.i >= 12 else None
        if b.in_("main", "main2") and b.i % 8 == 7:
            return lanes(J="..x...x...x.....", j="..............x.")
        return lanes(J=OFFBEAT)

    def shakes(b: Bar):
        if b.in_("main2", "out") or (b.in_("main") and b.i >= 8):
            return lanes(A=shake["A"])

    def sub(b: Bar):
        note = low(b.chord)
        if b.in_("bridge"):
            return f"{note}:16:70" if b.i >= 4 else None
        return pat("..x-..x-..x-..x-", note)

    def bass(b: Bar):
        if b.in_("bridge"):
            return None
        return roll(up(low(b.chord)), without(idea.bass[b.i % 2], (0, 4, 8, 12)))

    def air(b: Bar):
        if b.in_("bridge"):
            return f"{up(low(b.chord), 36)}:16"

    def piano(b: Bar):
        if b.in_("bridge") and b.i >= 4:
            return line(idea.motif if b.i % 8 < 4 else idea.answer, b)
        if idea.trick and b.in_("main2") and b.i >= 8:
            return harmonised(line(idea.motif, b), b.chord)

    def chords(b: Bar):
        if b.in_("main2", "bridge") or (b.in_("main") and b.i >= 8):
            return voicing(b.chord) + ":16"

    def warm(b: Bar):
        if b.in_("bridge", "out", "build"):
            return voicing(b.chord, 1) + ":16"

    def arp(b: Bar):
        if b.in_("main", "main2") or (b.in_("bridge") and b.i >= 8):
            t = tones(chord_of(b.chord)[0] + "4", chord_of(b.chord)[1])[:3]
            order = pick(idea, "arp", [[0, 1, 2, 3, 2, 1], [0, 2, 1, 3, 1, 2], [3, 2, 1, 0, 1, 2]])
            ring = t + [up(t[0])]
            return seq([ring[order[i % len(order)]] for i in range(BAR)])

    def tune(b: Bar):
        if b.in_("main2"):
            return line(idea.motif if b.i < 8 else idea.answer, b)

    def bells(b: Bar):
        if b.in_("build") or (b.in_("main") and b.i >= 8) or (b.in_("main2") and b.i >= 8):
            return thin(line(idea.motif, b))
        if b.in_("bridge") and b.i < 8:
            return thin(line(idea.answer, b), 8)

    kit = "kit_dnb_snip"
    a.track(kit, kick, vol=0.8)
    a.track(kit, snare, vol=0.5)
    a.track(kit, hats, vol=0.4)
    a.track(kit, shakes, vol=0.35)
    a.track("sub_round", sub, vol=0.55, duck=0.7, gate=0.98)
    a.track("bass_pluck", bass, vol=0.34, duck=0.6)
    a.track("grand", piano, vol=0.28, pan=0.2, echo=0.35, verb=0.4)
    a.track("sweep_soft", chords, vol=0.15, pan=-0.3, verb=0.5, gate=1, duck=0.3)
    a.track("pad_warm", warm, vol=0.18, pan=0.2, verb=0.5, gate=1)
    a.track("air", air, vol=0.12, verb=0.5, gate=1)
    a.track(figure, arp, name=label("figure", figure, "lead_soft", "arp"), vol=0.09, pan=-0.35, echo=0.5, verb=0.3, gate=0.6)
    a.track(lead, tune, vol=0.24, echo=0.35, verb=0.3)
    a.track(answer, bells, name=label("answer", answer, "glock", "bells"), vol=0.15, pan=0.4, echo=0.5, verb=0.4)
    return a.build()


def trance(idea: Idea) -> dict:
    """80 bars at 128 BPM, after the melodic trance the owner named: a steady kick, a hat between the kicks
    and a bass of three notes after every kick from the first bar; a clap and a mallet figure on the idea's
    rhythm; wide sweeping chords that dip with each kick; a 16-bar bridge with no drums where the tune is heard
    whole; the return with the tune on top; eight bars of kick and bass to turn."""
    bpm = 128
    lead, answer, figure = (voice(idea, "trance", part, usual) for part, usual in (("melody", "lead_soft"), ("answer", "glock"), ("figure", "vibes")))
    a = start(idea, "trance", "Trance", bpm, 0.0, 1.05, echo_at(bpm, 3, fb=0.45, mix=0.3), lead)
    a.section("start", [idea.chords[0]] * 8)
    a.section("build", list(idea.chords) * 2)
    a.section("main", list(idea.chords) * 4)
    a.section("bridge", list(idea.turn) * 2 + list(idea.chords) * 2)
    a.section("main2", list(idea.chords) * 6)
    a.section("out", list(idea.chords) * 2)

    a.only(OPENING, {"kick", "sub", "bass"})

    def kick(b: Bar):
        if not b.in_("bridge"):
            return lanes(K=half(FOUR) if b.last and b.in_("main") else FOUR)

    def snare(b: Bar):
        if b.in_("build", "main", "main2"):
            return lanes(S=BACKBEAT)

    def hats(b: Bar):
        if b.in_("bridge"):
            return " ".join(f"E:1:{40 + 6 * i}" for i in range(BAR)) if b.i >= 14 else None
        if b.in_("main2") and b.i % 8 == 7:
            return lanes(E="..x...x...x.....", U="..............x.")
        return lanes(E=OFFBEAT)

    def shakes(b: Bar):
        if b.in_("main", "main2"):
            return lanes(A="x.x.x.x.x.x.x.x.")

    def sub(b: Bar):
        note = low(b.chord)
        if b.in_("bridge"):
            return f"{note}:16:70" if b.i >= 8 else None
        return pat("..x-..x-..x-..x-", note)

    def bass(b: Bar):
        if not b.in_("bridge"):
            return roll(up(low(b.chord)), offbeat_bass(idea.bass[b.i % 2]))

    def plucks(b: Bar):
        if b.in_("build", "main", "main2") or (b.in_("bridge") and b.i >= 12):
            return riff_notes(idea.riff, b.chord)

    def chords(b: Bar):
        if b.in_("main", "main2") or (b.in_("bridge") and b.i >= 8):
            return voicing(b.chord) + ":16"

    def warm(b: Bar):
        if b.in_("bridge", "out"):
            return voicing(b.chord, 1) + ":16"

    def air(b: Bar):
        if b.in_("bridge"):
            return f"{up(low(b.chord), 36)}:16"

    def choir(b: Bar):
        if b.in_("main2") and b.i >= 16:
            return "+".join(voicing(b.chord, 1, 4).split("+")[:2]) + ":16"

    def mallets(b: Bar):
        if b.in_("bridge"):
            return line(idea.motif, b) if b.i < 8 else None
        if (b.in_("main") and b.i >= 8) or (b.in_("main2") and b.i >= 16):
            return thin(line(idea.motif, b))

    def tune(b: Bar):
        if b.in_("bridge") and b.i >= 8:
            return line(idea.answer, b)
        if b.in_("main2"):
            return line(idea.answer if 8 <= b.i < 16 else idea.motif, b)

    def bells(b: Bar):
        if b.in_("main2") and b.i >= 8:
            return thin(line(idea.motif, b), 8) if b.i >= 16 else arpeggio(b.chord, b)
        if b.in_("bridge") and b.i < 8:
            return arpeggio(b.chord, b)

    add_piano(a, idea, lambda b: b.in_("bridge") and b.i < 8, lambda b: b.in_("main2") and b.i >= 16)
    kit = "kit_dnb_click"
    a.track(kit, kick, vol=0.85)
    a.track(kit, snare, vol=0.5)
    a.track(kit, hats, vol=0.45, pitch=-9)
    a.track(kit, shakes, vol=0.3)
    a.track("sub_round", sub, vol=0.5, duck=0.7, gate=0.98)
    a.track("bass_pluck", bass, vol=0.36, duck=0.6)
    a.track(figure, plucks, name=label("figure", figure, "vibes", "plucks"), vol=0.2, pan=0.25, echo=0.5, verb=0.3)
    a.track("sweep_soft", chords, vol=0.17, pan=-0.2, verb=0.5, gate=1, duck=0.5)
    a.track("pad_warm", warm, vol=0.18, pan=0.2, verb=0.5, gate=1)
    a.track("air", air, vol=0.12, verb=0.5, gate=1)
    a.track("choir_ah", choir, vol=0.1, pan=-0.15, verb=0.6, gate=1)
    a.track("vibes", mallets, vol=0.28, echo=0.4, verb=0.5)
    a.track(lead, tune, vol=0.26, echo=0.4, verb=0.35)
    a.track(answer, bells, name=label("answer", answer, "glock", "bells"), vol=0.14, pan=-0.4, echo=0.5, verb=0.5)
    return a.build()


def techno(idea: Idea) -> dict:
    """80 bars at 130 BPM, after the melodic techno in the owner's folders (measured: 129 to 136 BPM, mostly 130;
    the kick from the first bars; the low end the loudest thing, a bass note on every sixteenth between the kicks;
    the hat on the offbeat; one bridge of 16 to 32 bars near the middle). A long heavy kick and the rolling bass
    from bar one; the offbeat hat; no snare or clap (his rule for techno); a repeating figure made of the tune's own notes; a dark pad; a
    bridge with no drums where the tune is heard whole; the return with the tune on top."""
    bpm = 130
    lead, answer, fig = (voice(idea, "techno", part, usual) for part, usual in (("melody", "lead_soft"), ("answer", "glock"), ("figure", "lead_soft")))
    a = start(idea, "techno", "Techno", bpm, 0.0, 1.2, echo_at(bpm, 3, fb=0.45, mix=0.3), lead)
    a.section("start", [idea.chords[0]] * 8)
    a.section("build", [idea.chords[0]] * 8)
    a.section("main", list(idea.chords) * 4)
    a.section("bridge", list(idea.turn) * 2 + list(idea.chords) * 2)
    a.section("main2", list(idea.chords) * 6)
    a.section("out", [idea.chords[0]] * 8)

    a.only(OPENING, {"kick", "sub", "bass"})

    def kick(b: Bar):
        if not b.in_("bridge"):
            return lanes(K=half(FOUR) if b.last and b.in_("main") else FOUR)

    def hats(b: Bar):
        if b.in_("bridge"):
            return " ".join(f"I:1:{40 + 6 * i}" for i in range(BAR)) if b.i >= 14 else None
        return lanes(i=OFFBEAT)

    def ticks(b: Bar):
        if b.in_("main2") or (b.in_("main") and b.i >= 8):
            return lanes(I="x.xxx.xxx.xxx.xx")

    def shakes(b: Bar):
        if b.in_("main2") and b.i >= 16:
            return lanes(A="x.x.x.x.x.x.x.x.")

    def sub(b: Bar):
        if b.in_("bridge"):
            return f"{low(b.chord)}:16:70" if b.i >= 8 else None
        return pat("..x-..x-..x-..x-", low(b.chord))

    def bass(b: Bar):
        if not b.in_("bridge"):
            return roll(up(low(b.chord)), offbeat_bass(idea.bass[b.i % 2]))

    def figure(b: Bar):                       # the notes of the tune's bar, round and round
        if b.in_("main", "main2", "out") or (b.in_("build") and b.i >= 4) or (b.in_("bridge") and b.i >= 8):
            notes = [n for n, _, _ in parts(line(idea.motif, b)) if n != "R"]
            return " ".join(f"{notes[i % len(notes)]}:1" if ch == "x" else "R:1" for i, ch in enumerate("x.xx.xx.x.xx.xx."))

    def air(b: Bar):
        if b.in_("bridge"):
            return f"{up(low(b.chord), 36)}:16"

    def chords(b: Bar):
        if b.in_("bridge", "main2") or (b.in_("main") and b.i >= 8):
            return voicing(b.chord) + ":16"

    def warm(b: Bar):
        if b.in_("bridge", "out", "build"):
            return voicing(b.chord, 1) + ":16"

    def tune(b: Bar):
        if b.in_("bridge") and b.i >= 8:
            return line(idea.motif, b)
        if b.in_("main2") and b.i >= 8:
            return line(idea.answer if b.i < 16 else idea.motif, b)

    def bells(b: Bar):
        if b.in_("bridge") and b.i < 8:
            return thin(line(idea.answer, b))
        if b.in_("main2") and not 8 <= b.i < 16:
            return thin(line(idea.motif, b)) if b.i < 8 else arpeggio(b.chord, b)

    add_piano(a, idea, lambda b: b.in_("bridge") and b.i < 8, lambda b: b.in_("main2") and b.i >= 16)
    kit = "kit_deep_crisp"
    a.track(kit, kick, vol=0.85)
    a.track(kit, hats, vol=0.4)
    a.track(kit, ticks, vol=0.34)
    a.track(kit, shakes, vol=0.3)
    a.track("sub_round", sub, vol=0.5, duck=0.7, gate=0.98)
    a.track("bass_fm", bass, vol=0.3, duck=0.6, gate=0.7)
    a.track(fig, figure, name=label("figure", fig, "lead_soft", "figure"), vol=0.12, pan=0.3, echo=0.5, verb=0.3, gate=0.5)
    a.track("sweep_soft", chords, vol=0.3, pan=-0.2, verb=0.5, gate=1, duck=0.5)
    a.track("pad_warm", warm, vol=0.18, pan=0.2, verb=0.5, gate=1)
    a.track("air", air, vol=0.12, verb=0.5, gate=1)
    a.track(lead, tune, vol=0.24, echo=0.4, verb=0.35)
    a.track(answer, bells, name=label("answer", answer, "glock", "bells"), vol=0.14, pan=-0.4, echo=0.5, verb=0.5)
    return a.build()


# ---- drum and bass -----------------------------------------------------------------------------------------------
def dnb(idea: Idea) -> dict:
    """88 bars at 160 BPM (80 at half time); every chord lasts two bars and the tune is at half speed, so it
    is sung at about the breakbeat song's pace while the drums run fast. It opens with the kick and the bass
    already in full swing, four bars, and ends on the same four; four bars of the two-step beat and the tune
    thinned; the drop, where a second rhythm (a very different pattern on a recorded kit, as loud as the first,
    every hit on an eighth note so the two line up) blends in under the whole tune; a bridge with no drums; the
    second rhythm back alone, then both with the answer."""
    bpm = 160
    lead, answer, figure = (voice(idea, "dnb", part, usual) for part, usual in (("melody", "lead_soft"), ("answer", "glock"), ("figure", "vibes")))
    a = start(idea, "dnb", "Drum and bass", bpm, 0.0, 0.9, echo_at(bpm, 3), lead)
    a.section("start", held(idea.chords, 2))
    a.section("drop", held(idea.chords, 2, 4))
    a.section("bridge", held(idea.turn, 2, 2))
    a.section("drop2", held(idea.chords, 2, 4)[:28])
    a.section("out", held(idea.chords, 2)[:4])
    a.only(LOOP, {"kick", "sub", "bass"})
    kicks = pick(idea, "fast beat", [("x.........x.....", "x.........x....."), ("x.........x.....", "x.....x...x....."), ("x.........x.....", "x.........xx....")])
    second = second_rhythm(idea, tuple(dict(K=k, S=BACKBEAT) for k in kicks))

    def leaving(b: Bar) -> bool:
        return b.last and b.in_("drop")

    def first(b: Bar) -> bool:                # the first rhythm rests while the second comes back alone
        return b.in_("start", "drop", "out") or (b.in_("drop2") and b.i >= 8)

    def kick(b: Bar):
        if first(b):
            return lanes(K=half(kicks[b.i % 2]) if leaving(b) else kicks[b.i % 2])

    def snare(b: Bar):
        if first(b):
            return lanes(S=half(BACKBEAT) if leaving(b) else BACKBEAT)

    def kick2(b: Bar):
        if b.in_("drop", "drop2"):
            return lanes(K=half(second[0]) if leaving(b) else second[0])

    def snare2(b: Bar):
        if b.in_("drop2") or (b.in_("drop") and b.i >= 8):
            return lanes(S=half(second[1]) if leaving(b) else second[1])

    def hats2(b: Bar):
        if b.in_("drop", "drop2"):
            return lanes(H=half(HATS_TWO) if leaving(b) else HATS_TWO)

    def hats(b: Bar):
        if not first(b):
            return None
        return lanes(D=OFFBEAT) if b.in_("start") else lanes(D="X.x.X.x.X.x.X.x.")

    def shakes(b: Bar):
        if b.in_("drop2") or (b.in_("drop") and b.i >= 16):
            return lanes(A="x.x.x.x.x.x.x.x.") if b.in_("drop") else lanes(A="x.x.x.x.x.x.x.x.")

    def sub(b: Bar):
        note = low(b.chord)
        if b.in_("bridge"):
            return f"{note}:16:70"
        return shaped(note, halve(idea.bass[b.i % 2]))           # in full swing from the first bar

    def bass(b: Bar):
        if not b.in_("bridge"):
            return shaped(up(low(b.chord)), halve(idea.bass[b.i % 2]))

    def chords(b: Bar):
        if b.in_("drop", "bridge", "drop2"):
            return voicing(b.chord) + ":16"

    def warm(b: Bar):
        if b.in_("bridge"):
            return voicing(b.chord, 1) + ":16"

    def tune(b: Bar):
        if b.in_("start"):
            return thin(line(idea.motif, b, 2), 8)
        if b.in_("drop"):
            return line(idea.motif, b, 2)
        if b.in_("drop2"):
            return line(idea.answer if b.i < 16 else idea.motif, b, 2)

    def bells(b: Bar):
        if b.in_("bridge"):
            return thin(line(idea.answer, b, 2))
        if b.in_("drop2") and b.i >= 16:
            return thin(line(idea.motif, b, 2), 8)

    def mallets(b: Bar):
        if (b.in_("drop", "drop2") and b.i >= 16) or (b.in_("bridge") and b.i >= 8):
            t = tones(chord_of(b.chord)[0] + "4", chord_of(b.chord)[1])[:3]
            return seq([t[0], t[2], up(t[0]), t[1]] if b.i % 2 == 0 else [t[2], up(t[1]), up(t[0]), t[2]], 4)

    add_piano(a, idea, lambda b: b.in_("bridge"), lambda b: b.in_("drop2") and b.i >= 16, 2)
    kit = "kit_dnb_dnb"
    for fn, vol in ((kick, 0.8), (snare, 0.7), (hats, 0.45), (shakes, 0.2)):
        a.track(kit, fn, vol=vol)
    for fn, vol in ((kick2, 0.7), (snare2, 0.65), (hats2, 0.4)):
        a.track("kit_real_fat", fn, vol=vol, pitch=2)
    a.track("sub_round", sub, vol=0.6, duck=0.6, gate=0.98)
    a.track("bass_fm", bass, vol=0.28, duck=0.5, gate=0.8)
    a.track("sweep_soft", chords, vol=0.14, pan=-0.3, verb=0.5, gate=1)
    a.track("pad_warm", warm, vol=0.18, pan=0.2, verb=0.5, gate=1)
    a.track(lead, tune, vol=0.24, echo=0.3, verb=0.3)
    a.track(answer, bells, name=label("answer", answer, "glock", "bells"), vol=0.15, pan=-0.4, echo=0.5, verb=0.4)
    a.track(figure, mallets, name=label("figure", figure, "vibes", "mallets"), vol=0.2, pan=0.35, echo=0.4, verb=0.4)
    return a.build()


# "Stop making downtempo and breakbeat songs. The progressive, trance, techno, and ambient are the only ones that
# work other than the ones I already approved" (the owner, 2026-12-03). Drum and bass never had a candidate either.
RETIRED = ("breakbeat", "downtempo", "dnb")
# "Stop making downtempo and breakbeat songs. The progressive, trance, techno, and ambient are the only ones that
# work other than the ones I already approved" (the owner, 2026-12-03). Drum and bass never had a candidate either.
RETIRED = ("breakbeat", "downtempo", "dnb")
# ---- jingles -----------------------------------------------------------------------------------------------------
def jingles(idea: Idea) -> list[dict]:
    """A stage's three one-shots in its song's key, made of the idea's own tune and chords, on the piano, a
    warm pad, bells and the sub: `<id>_start` (two bars: the tune's first bar, then its home chord), `<id>_clear`
    (four bars: the answer's first two bars over the bridge's brighter chords, a climb, the home chord in the
    major) and `<id>_fail` (two slow bars: a line that falls to the home note)."""
    root, kind = chord_of(idea.chords[0])
    bright = idea.turn[0]
    scale = (7, 5, 3, 2) if kind in ("min", "m7") else (7, 5, 4, 2)
    home_major = root

    def make(tag: str, title: str, bpm: float, bars: list, parts_: dict, level: float = 1.0) -> dict:
        a = Arrangement(f"{idea.id}_{tag}", f"{idea.title}: {title}", bpm=bpm, echo=echo_at(bpm, 3, fb=0.35, mix=0.3), loop=False, level=level)
        a.section("all", bars)
        for name_, (inst, lines, opts) in parts_.items():
            a.track(inst, lambda b, lines=lines: lines[b.i], name=name_, **opts)
        return a.build()

    top = up(root + "4", 12)
    start = make("start", "stage start", 132, [idea.chords[0]] * 2, {
        "piano": ("grand", [idea.motif[0], harmonised(f"{top}:16", idea.chords[0])], dict(vol=0.4, echo=0.3, verb=0.4)),
        "pad": ("pad_warm", [voicing(idea.chords[0]) + ":16", voicing(idea.chords[0], 1) + ":16"], dict(vol=0.2, verb=0.5, gate=1)),
        "bells": ("glock", [None, seq(tones(root + "5", kind)[:3] + [up(root + "5")], 2) + " R:8"], dict(vol=0.18, pan=-0.3, echo=0.5, verb=0.4)),
        "sub": ("sub_round", [f"{low(idea.chords[0])}:16"] * 2, dict(vol=0.55, gate=1))})
    t = tones(root + "4", "maj")
    clear = make("clear", "stage clear", 132, [bright, idea.turn[1], idea.turn[2], home_major], {
        "piano": ("grand", [idea.answer[0], idea.answer[1], seq([t[0], t[1], t[2], up(t[0]), up(t[1]), up(t[2]), up(t[0], 24), up(t[2])], 2),
                            "+".join([t[2], up(t[0]), up(t[1])]) + ":16"], dict(vol=0.4, echo=0.3, verb=0.4)),
        "pad": ("pad_warm", [voicing(c, i % 2) + ":16" for i, c in enumerate([bright, idea.turn[1], idea.turn[2], home_major])], dict(vol=0.2, verb=0.5, gate=1)),
        "bells": ("glock", [None, None, None, seq([up(t[0], 12), up(t[1], 12), up(t[2], 12), up(t[0], 24)], 2) + " R:8"], dict(vol=0.18, pan=-0.3, echo=0.5, verb=0.4)),
        "sub": ("sub_round", [f"{low(c)}:16" for c in [bright, idea.turn[1], idea.turn[2], home_major]], dict(vol=0.55, gate=1))})
    fall = seq([up(root + "4", s) for s in scale], 4)
    fail = make("fail", "mission failed", 84, [idea.chords[0]] * 2, {
        "piano": ("grand", [fall, f"{root}4:16"], dict(vol=0.4, echo=0.4, verb=0.5)),
        "pad": ("pad_warm", [voicing(idea.chords[0]) + ":16"] * 2, dict(vol=0.22, verb=0.6, gate=1)),
        "sub": ("sub_round", [f"{low(idea.chords[0])}:16"] * 2, dict(vol=0.5, gate=1))}, level=1.3)
    return [start, clear, fail]


STYLES = {"breakbeat": breakbeat, "downtempo": downtempo, "ambient": ambient, "progressive": progressive, "trance": trance, "techno": techno,
          "dnb": dnb}


def versions(idea: Idea, styles: list[str] | None = None) -> list[dict]:
    """The idea in the styles asked for, in the styles' order; when none is named, the four in use (RETIRED
    styles are made only by name). What the owner scrapped is left out by naming the rest."""
    unknown = sorted(set(styles or []) - set(STYLES))
    if unknown:
        raise ValueError(f"{idea.id}: no such style: {unknown} (there are: {list(STYLES)})")
    return [fn(idea) for name, fn in STYLES.items() if (name not in RETIRED if styles is None else name in styles)]
