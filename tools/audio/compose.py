"""Helpers for writing a song, and the command that turns an arrangement into a song file.

  python tools/audio/compose.py tools/audio/arrangements/<id>.py      writes data/audio/songs/<id>.json
  python tools/audio/compose.py --all                                 every arrangement
  python tools/audio/compose.py --check                               exit 1 if a song file is not what its arrangement gives

A song file (data/audio/songs/<id>.json, docs/designs/phase-b.md section 4.1) is what the sound tool renders and
the only thing the game's music is made from. It is long, one string of note tokens a bar a track, so a song is
written as an arrangement: a short Python file with one function, `song()`, that lays out sections and says
what each track plays in a bar. This module gives it its vocabulary. How to write one that sounds right is the
skill `.claude/skills/acen-songs/SKILL.md`.

    from compose import *
    def song():
        a = Arrangement("my_song", "My song", bpm=104, echo=ECHO_104, swing=0.08)
        a.section("groove", ["E", "E", "E", "E"])
        a.track("kit2", lambda b: lanes(K="x.....x...x.....", S="....x.......x..."), vol=0.9, drive=2)
        a.track("subdeep", lambda b: f"{b.chord}1:12 R:4", vol=0.7)
        return a.build()

A track's function gets a Bar (its section, its place in it, its chord) and returns the bar's tokens, 16 steps
long, or None for a silent bar.
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hifi
import render

ROOT = Path(__file__).resolve().parents[2]
ARRANGEMENTS = Path(__file__).resolve().parent / "arrangements"
PITCHES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
CHORDS = {"maj": (0, 4, 7), "min": (0, 3, 7), "7": (0, 4, 7, 10), "maj7": (0, 4, 7, 11), "m7": (0, 3, 7, 10),
          "sus4": (0, 5, 7), "sus2": (0, 2, 7), "aug": (0, 4, 8), "5": (0, 7), "add9": (0, 4, 7, 14), "m9": (0, 3, 7, 14)}
BAR = 16
SOFT, ACCENT = 55, 130
ECHO_104 = {"delay": 0.144, "fb": 0.35, "mix": 0.3, "tone": 3000}     # one step at 104 BPM
ECHO_108 = {"delay": 0.139, "fb": 0.35, "mix": 0.3, "tone": 3200}     # one step at 108 BPM

__all__ = ["Arrangement", "Bar", "midi", "name", "up", "chord", "tones", "pat", "lanes", "roll", "seq", "rest", "steps_of",
           "parts", "join", "shift", "stretch", "thin", "echo_at", "ECHO_104", "ECHO_108", "BAR"]


def echo_at(bpm: float, steps: int = 3, fb: float = 0.3, mix: float = 0.25, tone: float = 4000) -> dict:
    """An echo in time with the song: `steps` sixteenths long, shortened by octaves of time until it fits the
    longest delay the tool allows."""
    delay = steps * 15 / bpm
    while delay > 0.24:
        delay /= 2
    return {"delay": round(delay, 4), "fb": fb, "mix": mix, "tone": tone}


def midi(note: str) -> int:
    m = render.NOTE.match(note)
    if not m:
        raise ValueError(f"'{note}' is not a note")
    return (int(m.group(2)) + 1) * 12 + render.SEMI[m.group(1)]


def name(number: int) -> str:
    return f"{PITCHES[number % 12]}{number // 12 - 1}"


def up(note: str, semitones: int = 12) -> str:
    """The note moved by semitones (an octave up by default; negative goes down)."""
    return name(midi(note) + semitones)


def tones(root: str, kind: str = "maj") -> list[str]:
    """The notes of a chord from its root note, lowest first."""
    return [up(root, s) for s in CHORDS[kind]]


def chord(root: str, kind: str = "maj", inversion: int = 0) -> str:
    """A chord as a token head: chord("E3", "7") is "E3+G#3+B3+D4". Each inversion lifts the lowest note an octave."""
    notes = tones(root, kind)
    for _ in range(inversion):
        notes = notes[1:] + [up(notes[0])]
    return "+".join(notes)


def rest(steps: int = BAR) -> str:
    return f"R:{steps}"


def steps_of(text: str) -> int:
    return sum(int(tok.split(":")[1]) for tok in text.split())


def parts(text: str) -> list[tuple[str, int, str]]:
    """A bar's tokens as (head, steps, loudness suffix)."""
    out = []
    for tok in text.split():
        head, steps, *loud = tok.split(":")
        out.append((head, int(steps), f":{loud[0]}" if loud else ""))
    return out


def join(items: list[tuple[str, int, str]]) -> str:
    """Tokens from (head, steps, loudness suffix), neighbouring rests made one."""
    out: list[tuple[str, int, str]] = []
    for head, steps, loud in items:
        if steps <= 0:
            continue
        if head == "R" and out and out[-1][0] == "R":
            out[-1] = ("R", out[-1][1] + steps, "")
        else:
            out.append((head, steps, "" if head == "R" else loud))
    return " ".join(f"{h}:{n}{l}" for h, n, l in out)


def shift(text: str, semitones: int) -> str:
    """The same line moved by semitones (12 is an octave up)."""
    return join([(h if h == "R" else "+".join(up(n, semitones) for n in h.split("+")), n, l) for h, n, l in parts(text)])


def stretch(text: str) -> list[str]:
    """One bar played at half speed, as two bars. A note that would cross the bar line stops at it."""
    bars: list[list[tuple[str, int, str]]] = [[], []]
    at = 0
    for head, steps, loud in parts(text):
        start, end = at * 2, (at + steps) * 2
        at += steps
        for b in (0, 1):
            lo, hi = max(start, b * BAR), min(end, (b + 1) * BAR)
            if hi > lo:
                bars[b].append((head if lo == start else "R", hi - lo, loud))
    return [join(b) for b in bars]


def thin(text: str, keep: int = 4) -> str:
    """The line with only the notes that start on every `keep`th step, each held until the next kept note or
    the bar's end: the same tune said in fewer notes."""
    at, kept = 0, []
    for head, steps, loud in parts(text):
        if head != "R" and at % keep == 0:
            kept.append((at, head, loud))
        at += steps
    out, pos = [], 0
    for i, (start, head, loud) in enumerate(kept):
        end = kept[i + 1][0] if i + 1 < len(kept) else BAR
        out += [("R", start - pos, ""), (head, end - start, loud)]
        pos = end
    return join(out + [("R", BAR - pos, "")])


def unapproved(song: dict) -> list[str]:
    """Every instrument the song uses that the owner has neither approved (hifi.APPROVED) nor has on trial on
    the page now with him (hifi.WAITING), sorted."""
    used = set()
    for tr in song["tracks"]:
        kit = render.KITS.get(tr["inst"])
        for tok in render.tokens(tr):
            borrowed, names, _, _ = render.parse_token(tok, kit or False)
            if borrowed or not kit:
                used.add(borrowed or tr["inst"])
            else:
                used |= {kit[n][0] if n in kit else "riser (Z)" for n in names}
    return sorted(used - hifi.USABLE)


def pat(pattern: str, head: str) -> str:
    """A rhythm of one note or chord: x starts it, X starts it accented, o starts it soft, - holds it, . rests.
    pat("x-.o", "C4") is "C4:2 R:1 C4:1:55"."""
    out, i = [], 0
    while i < len(pattern):
        ch = pattern[i]
        j = i + 1
        if ch in "xXo":
            while j < len(pattern) and pattern[j] == "-":
                j += 1
            loud = {"x": "", "X": f":{ACCENT}", "o": f":{SOFT}"}[ch]
            out.append(f"{head}:{j - i}{loud}")
        elif ch == ".":
            while j < len(pattern) and pattern[j] == ".":
                j += 1
            out.append(f"R:{j - i}")
        else:
            raise ValueError(f"'{ch}' in the rhythm '{pattern}': use x X o - .")
        i = j
    return " ".join(out)


def lanes(**letters: str) -> str:
    """One bar of drums from a rhythm per kit letter: lanes(K="x.....x...", S="....x..."). In a lane x is a hit,
    X an accent, o a soft hit, . nothing. Hits on the same step must be equally loud (give a kit two tracks when
    its hats and its drums need their own dynamics)."""
    width = {len(p) for p in letters.values()}
    if len(width) != 1:
        raise ValueError(f"the lanes differ in length: { {k: len(p) for k, p in letters.items()} }")
    out = []
    for step in range(width.pop()):
        hits = [(k, p[step]) for k, p in letters.items() if p[step] != "."]
        if not hits:
            out.append("R:1")
            continue
        kinds = {ch for _, ch in hits}
        if len(kinds) > 1 or not kinds <= set("xXo"):
            raise ValueError(f"step {step + 1}: hits of different loudness in one track ({hits})")
        loud = {"x": "", "X": f":{ACCENT}", "o": f":{SOFT}"}[kinds.pop()]
        out.append("+".join(k for k, _ in hits) + f":1{loud}")
    return " ".join(out)


def roll(low: str, shape: str) -> str:
    """A bass bar of single steps from one note: L the low note, H its octave, T the minor third above it, F the
    fifth, S the flat seventh; the small letter is the same note soft; . a rest.
    roll("E1", "LLHL") is "E1:1 E1:1 E2:1 E1:1"."""
    semis = {"L": 0, "H": 12, "T": 3, "F": 7, "S": 10}
    out = []
    for ch in shape:
        if ch == ".":
            out.append(("R", 1, ""))
        elif ch.upper() in semis:
            out.append((up(low, semis[ch.upper()]), 1, f":{SOFT}" if ch.islower() else ""))
        else:
            raise ValueError(f"'{ch}' in the bass shape '{shape}': use L H T F S, their small letters, and .")
    return join(out)


def seq(notes: list[str], length: int = 1) -> str:
    """Notes of one length in a row: seq(["E5", "G#5"], 2) is "E5:2 G#5:2". "R" is a rest."""
    return " ".join(f"{n}:{length}" for n in notes)


class Bar:
    """One bar as a track's function sees it."""

    def __init__(self, sec: str, i: int, n: int, chord, k: int) -> None:
        self.sec = sec          # the section's name
        self.i = i              # the bar's place in its section, from 0
        self.n = n              # bars in the section
        self.chord = chord      # what the section gave for this bar
        self.k = k              # the bar's place in the song, from 0
        self.first = i == 0
        self.last = i == n - 1

    def in_(self, *sections: str) -> bool:
        return self.sec in sections


class Arrangement:
    """A song laid out as sections of bars; each track maps a bar to its tokens."""

    def __init__(self, song_id: str, title: str, bpm: float, echo: dict, swing: float = 0.0, loop: bool = True,
                 level: float = 1.0) -> None:
        """`level` scales every track's volume: one knob to bring a finished mix to the right loudness."""
        self.level = level
        self.head = {"version": 1, "id": song_id, "title": title, "bpm": bpm, "loop": loop, "chain": "clean", "echo": dict(echo)}
        if swing:
            self.head["swing"] = swing
        self.bars: list[Bar] = []
        self.tracks: list[tuple[dict, object]] = []
        self.mix: dict[str, float] = {}          # track name: a multiplier on its volume (0 leaves the track out)
        self.usual: dict[str, float] = {}        # the same, for tracks the mix does not name; a name with no track is ignored
        self.alone: tuple[set, set] = (set(), set())

    def only(self, bars: set, names: set) -> None:
        """In these bars of the song (counted from 0; -1 is the last) only the named tracks play. How a song
        opens on kick and bass and ends on them, so that nothing rings over the loop's restart."""
        self.alone = (set(bars), set(names))

    def section(self, sec: str, chords: list) -> None:
        for i, c in enumerate(chords):
            self.bars.append(Bar(sec, i, len(chords), c, len(self.bars)))

    def track(self, inst: str, fn, **options) -> None:
        """A track is named after its function unless `name` says otherwise; the name is what a mixing page
        shows and what `mix` refers to."""
        name = options.pop("name", None) or getattr(fn, "__name__", "track").strip("<>")
        vol = options.get("vol", render.DEFAULT_TRACK_VOL) * self.level * self.mix.get(name, self.usual.get(name, 1.0))
        self.tracks.append(({"inst": inst, "name": name, **options, "vol": round(vol, 4)}, fn))

    def build(self) -> dict:
        tracks = []
        names = [options["name"] for options, _ in self.tracks]
        unknown = sorted(set(self.mix) - set(names))
        if unknown or len(set(names)) != len(names):
            raise ValueError(f"{self.head['id']}: " + (f"the mix names tracks that do not exist: {unknown} (there are: {names})" if unknown
                                                    else f"two tracks share a name: {names}"))
        for options, fn in self.tracks:
            if options["vol"] <= 0:
                continue
            notes = []
            for bar in self.bars:
                quiet = (bar.k in self.alone[0] or bar.k - len(self.bars) in self.alone[0]) and options["name"] not in self.alone[1]
                text = (None if quiet else fn(bar)) or rest()
                if steps_of(text) != BAR:
                    raise ValueError(f"{options['inst']}, {bar.sec} bar {bar.i + 1}: {steps_of(text)} steps, not {BAR}: {text}")
                notes.append(text)
            if any(n != rest() for n in notes):
                tracks.append({**options, "notes": notes})
        song = {**self.head, "tracks": tracks}
        bad = render.song_problems(song) + [f"'{n}' is not an instrument the owner approved (hifi.APPROVED)" for n in unapproved(song)]
        if bad:
            raise ValueError(f"{song['id']}: " + "; ".join(bad))
        return song


def load(path: Path) -> list[dict]:
    """Runs an arrangement file and returns its songs: what `songs()` gives, or the one song of `song()`. Each
    is named as the file is, or `<file>_<style>` for a version."""
    spec = importlib.util.spec_from_file_location(f"arrangement_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    songs = module.songs() if hasattr(module, "songs") else [module.song()]
    ids = [s["id"] for s in songs]
    if not ids or any(i != path.stem and not i.startswith(path.stem + "_") for i in ids) or len(set(ids)) != len(ids):
        raise ValueError(f"{path.name}: its songs are {ids}; each must be '{path.stem}' or '{path.stem}_<style>'")
    return songs


def text_of(song: dict) -> bytes:
    """The song file's bytes: one track's bar to a line."""
    head = {k: v for k, v in song.items() if k != "tracks"}
    lines = [json.dumps(head)[:-1] + ', "tracks": [']
    for ti, tr in enumerate(song["tracks"]):
        opts = {k: v for k, v in tr.items() if k != "notes"}
        lines.append("  " + json.dumps(opts)[:-1] + ', "notes": [')
        lines += [f"    {json.dumps(n)}{',' if i < len(tr['notes']) - 1 else ''}" for i, n in enumerate(tr["notes"])]
        lines.append("  ]}" + ("," if ti < len(song["tracks"]) - 1 else ""))
    lines.append("]}")
    return ("\n".join(lines) + "\n").encode("utf-8")


def stale(folder: Path = ARRANGEMENTS, songs: Path = render.SONG_DIR) -> list[str]:
    """Songs whose file is missing or is not what its arrangement gives now, and song files no arrangement makes."""
    out, made = [], set()
    for path in sorted(folder.glob("*.py")):
        for song in load(path):
            made.add(song["id"])
            target = songs / f"{song['id']}.json"
            if not target.is_file() or target.read_bytes().replace(b"\r\n", b"\n") != text_of(song):
                out.append(song["id"])
    return out + sorted(p.stem for p in songs.glob("*.json") if p.stem not in made)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Turn an arrangement into a song file.")
    ap.add_argument("arrangement", nargs="?", type=Path)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.check:
            old = stale()
            for song_id in old:
                print(f"PROBLEM: data/audio/songs/{song_id}.json is not what an arrangement in tools/audio/arrangements/ gives")
            print("song files match their arrangements" if not old else f"{len(old)} to rebuild (python tools/audio/compose.py --all)")
            return 1 if old else 0
        paths = sorted(ARRANGEMENTS.glob("*.py")) if a.all else [a.arrangement] if a.arrangement else []
        if not paths:
            ap.error("give an arrangement file, --all or --check")
        for song in [s for path in paths for s in load(path)]:
            target = render.SONG_DIR / f"{song['id']}.json"
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(text_of(song))
            bars = render.song_steps(song) // BAR
            print(f"{target.relative_to(ROOT).as_posix()} ({bars} bars, {bars * BAR * render.step_of(song):.0f} s, {len(song['tracks'])} tracks)")
        return 0
    except (ValueError, OSError) as e:
        print(f"Cannot build the song: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
