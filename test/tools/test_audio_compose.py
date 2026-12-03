"""The vocabulary for writing songs and the command that turns an arrangement into a song file
(tools/audio/compose.py)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
import compose
import render
from compose import Arrangement, chord, lanes, pat, roll, seq, tones, up

SMALL = '''from compose import *
def song():
    a = Arrangement("small", "Small", bpm=104, echo=ECHO_104, swing=0.1, level=0.5)
    a.section("one", ["E", "A"])
    a.track("kit2", lambda b: lanes(K="x.......x.......", S="....x.......x..."), vol=0.8, drive=2)
    a.track("subdeep", lambda b: f"{b.chord}1:12 R:4" if b.first else None, vol=0.6)
    a.track("lead", lambda b: None)
    return a.build()
'''


class Notes(unittest.TestCase):
    def test_note_arithmetic(self) -> None:
        self.assertEqual(compose.midi("A4"), 69)
        self.assertEqual(compose.name(60), "C4")
        self.assertEqual([up("E1"), up("B1", 1), up("C3", -1), up("A#4", 2)], ["E2", "C2", "B2", "C5"])
        with self.assertRaises(ValueError):
            compose.midi("H2")

    def test_chords(self) -> None:
        self.assertEqual(tones("E3", "7"), ["E3", "G#3", "B3", "D4"])
        self.assertEqual(chord("A3", "min"), "A3+C4+E4")
        self.assertEqual(chord("A3", "min", 1), "C4+E4+A4")
        self.assertEqual(chord("C4"), "C4+E4+G4")


class Rhythm(unittest.TestCase):
    def test_a_rhythm_of_one_note(self) -> None:
        self.assertEqual(pat("x-.o", "C4"), "C4:2 R:1 C4:1:55")
        self.assertEqual(pat("..X---..", "C4+E4"), "R:2 C4+E4:4:130 R:2")
        self.assertEqual(compose.steps_of(pat("..x..x..x...x.x.", "E4")), 16)
        with self.assertRaises(ValueError):
            pat("x?", "C4")

    def test_drum_lanes_merge_by_step(self) -> None:
        self.assertEqual(lanes(K="x..x", H="x.o."), "K+H:1 R:1 H:1:55 K:1")
        self.assertEqual(lanes(H="Xo"), "H:1:130 H:1:55")
        with self.assertRaisesRegex(ValueError, "different loudness"):
            lanes(K="x", H="o")
        with self.assertRaisesRegex(ValueError, "differ in length"):
            lanes(K="x.", H="x")

    def test_a_rolling_bass_bar(self) -> None:
        self.assertEqual(roll("E1", "LLH.lh"), "E1:1 E1:1 E2:1 R:1 E1:1:55 E2:1:55")
        with self.assertRaises(ValueError):
            roll("E1", "LLX")

    def test_a_run_of_notes(self) -> None:
        self.assertEqual(seq(["E5", "G#5", "R"], 2), "E5:2 G#5:2 R:2")


class Arranging(unittest.TestCase):
    def test_bars_know_their_place(self) -> None:
        a = Arrangement("x", "X", 104, compose.ECHO_104)
        a.section("one", ["E", "A", "B"])
        a.section("two", ["D"])
        self.assertEqual([(b.sec, b.i, b.n, b.chord, b.k, b.first, b.last) for b in a.bars],
                         [("one", 0, 3, "E", 0, True, False), ("one", 1, 3, "A", 1, False, False),
                          ("one", 2, 3, "B", 2, False, True), ("two", 0, 1, "D", 3, True, True)])
        self.assertTrue(a.bars[0].in_("one", "three"))

    def test_a_bar_of_the_wrong_length_is_refused_with_its_place(self) -> None:
        a = Arrangement("x", "X", 104, compose.ECHO_104)
        a.section("one", ["E"])
        a.track("sub", lambda b: "E1:15")
        with self.assertRaisesRegex(ValueError, "sub, one bar 1: 15 steps"):
            a.build()

    def test_a_bad_song_is_refused(self) -> None:
        a = Arrangement("x", "X", 104, compose.ECHO_104)
        a.section("one", ["E"])
        a.track("tuba", lambda b: "E1:16")
        with self.assertRaisesRegex(ValueError, "no such instrument"):
            a.build()


class Command(unittest.TestCase):
    def test_an_arrangement_becomes_a_song_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "small.py").write_text(SMALL, encoding="utf-8")
            song = compose.load(tmp / "small.py")
            self.assertEqual(render.song_problems(song, "small"), [])
            self.assertEqual((song["swing"], len(song["tracks"])), (0.1, 2))          # the silent track is left out
            self.assertEqual([t["vol"] for t in song["tracks"]], [0.4, 0.3])          # level scales every track
            self.assertEqual(song["tracks"][1]["notes"], ["E1:12 R:4", "R:16"])
            text = compose.text_of(song)
            self.assertEqual(json.loads(text), song)
            self.assertEqual(text.count(b"\n"), 2 + 2 * 4)                           # a bar to a line
            self.assertEqual(compose.stale(tmp, tmp), ["small"])
            (tmp / "small.json").write_bytes(text)
            self.assertEqual(compose.stale(tmp, tmp), [])
            (tmp / "other.py").write_text(SMALL, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "not the file's name"):
                compose.load(tmp / "other.py")

    def test_the_repositorys_arrangements_build(self) -> None:
        for path in sorted(compose.ARRANGEMENTS.glob("*.py")):
            song = compose.load(path)
            self.assertEqual(render.song_steps(song) % 16, 0, path.stem)
            self.assertTrue(song["loop"], path.stem)


if __name__ == "__main__":
    unittest.main()
