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
           "ECHO_104", "ECHO_108", "BAR"]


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
    """A rolling bass bar of single steps from one note and its octave: L the low note, H the octave above,
    l and h the same but soft, . a rest. roll("E1", "LLHL") is "E1:1 E1:1 E2:1 E1:1"."""
    high = up(low)
    table = {"L": f"{low}:1", "H": f"{high}:1", "l": f"{low}:1:{SOFT}", "h": f"{high}:1:{SOFT}", ".": "R:1"}
    try:
        return " ".join(table[ch] for ch in shape)
    except KeyError as e:
        raise ValueError(f"{e} in the bass shape '{shape}': use L H l h .") from e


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
        self.head = {"version": 1, "id": song_id, "title": title, "bpm": bpm, "loop": loop, "echo": dict(echo)}
        if swing:
            self.head["swing"] = swing
        self.bars: list[Bar] = []
        self.tracks: list[tuple[dict, object]] = []

    def section(self, sec: str, chords: list) -> None:
        for i, c in enumerate(chords):
            self.bars.append(Bar(sec, i, len(chords), c, len(self.bars)))

    def track(self, inst: str, fn, **options) -> None:
        options = {**options, "vol": round(options.get("vol", render.DEFAULT_TRACK_VOL) * self.level, 4)}
        self.tracks.append(({"inst": inst, **options}, fn))

    def build(self) -> dict:
        tracks = []
        for options, fn in self.tracks:
            notes = []
            for bar in self.bars:
                text = fn(bar) or rest()
                if steps_of(text) != BAR:
                    raise ValueError(f"{options['inst']}, {bar.sec} bar {bar.i + 1}: {steps_of(text)} steps, not {BAR}: {text}")
                notes.append(text)
            if any(n != rest() for n in notes):
                tracks.append({**options, "notes": notes})
        song = {**self.head, "tracks": tracks}
        bad = render.song_problems(song)
        if bad:
            raise ValueError(f"{song['id']}: " + "; ".join(bad))
        return song


def load(path: Path) -> dict:
    """Runs an arrangement file and returns its song."""
    spec = importlib.util.spec_from_file_location(f"arrangement_{path.stem}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    song = module.song()
    if song["id"] != path.stem:
        raise ValueError(f"{path.name}: the song's id is '{song['id']}', not the file's name")
    return song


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
    """Arrangements whose song file is missing or is not what they give now."""
    out = []
    for path in sorted(folder.glob("*.py")):
        target = songs / f"{path.stem}.json"
        if not target.is_file() or target.read_bytes().replace(b"\r\n", b"\n") != text_of(load(path)):
            out.append(path.stem)
    return out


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
                print(f"PROBLEM: data/audio/songs/{song_id}.json is not what tools/audio/arrangements/{song_id}.py gives")
            print("song files match their arrangements" if not old else f"{len(old)} to rebuild (python tools/audio/compose.py --all)")
            return 1 if old else 0
        paths = sorted(ARRANGEMENTS.glob("*.py")) if a.all else [a.arrangement] if a.arrangement else []
        if not paths:
            ap.error("give an arrangement file, --all or --check")
        for path in paths:
            song = load(path)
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
