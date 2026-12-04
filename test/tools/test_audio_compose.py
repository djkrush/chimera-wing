"""The vocabulary for writing songs and the command that turns an arrangement into song files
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
    a.track("kit_deep_crisp", lambda b: lanes(K="x.......x.......", S="....x.......x..."), vol=0.8)
    a.track("sub_round", lambda b: f"{b.chord}1:12 R:4" if b.first else None, vol=0.6, duck=0.6, name="sub")
    a.track("grand", lambda b: None, name="piano")
    return a.build()
'''
TWO = SMALL.replace("def song():", "def one(song_id):").replace('"small"', "song_id") + '''
def songs():
    return [one("small"), one("small_slow")]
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

    def test_an_echo_in_time_fits_the_tools_limit(self) -> None:
        self.assertEqual(compose.echo_at(120)["delay"], 0.1875)          # three sixteenths
        self.assertEqual(compose.echo_at(71)["delay"], round(3 * 15 / 71 / 4, 4))
        for bpm in (68, 86, 108, 124, 172):
            self.assertEqual(render.echo_problems(compose.echo_at(bpm), "x"), [])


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

    def test_a_bass_bar_from_one_note(self) -> None:
        self.assertEqual(roll("E1", "LLH.lh"), "E1:1 E1:1 E2:1 R:1 E1:1:55 E2:1:55")
        self.assertEqual(roll("A1", "LTFS..t"), "A1:1 C2:1 E2:1 G2:1 R:2 C2:1:55")
        with self.assertRaises(ValueError):
            roll("E1", "LLX")

    def test_a_run_of_notes(self) -> None:
        self.assertEqual(seq(["E5", "G#5", "R"], 2), "E5:2 G#5:2 R:2")


class Lines(unittest.TestCase):
    TUNE = "A4:3 C5:1 E5:2 A5:4 G5:2:70 E5:4"

    def test_tokens_come_apart_and_go_back(self) -> None:
        self.assertEqual(compose.parts("A4:3 R:1 C5+E5:2:70"), [("A4", 3, ""), ("R", 1, ""), ("C5+E5", 2, ":70")])
        self.assertEqual(compose.join(compose.parts(self.TUNE)), self.TUNE)
        self.assertEqual(compose.join([("R", 2, ""), ("R", 3, ""), ("C4", 0, ""), ("C4", 1, "")]), "R:5 C4:1")

    def test_a_line_moves_by_semitones(self) -> None:
        self.assertEqual(compose.shift("A4:3 R:1 C5+E5:2:70", 12), "A5:3 R:1 C6+E6:2:70")
        self.assertEqual(compose.shift(compose.shift(self.TUNE, 7), -7), self.TUNE)

    def test_a_bar_at_half_speed_is_two_bars(self) -> None:
        first, second = compose.stretch(self.TUNE)
        self.assertEqual(first, "A4:6 C5:2 E5:4 A5:4")           # the A5 would cross the line: it stops there
        self.assertEqual(second, "R:4 G5:4:70 E5:8")
        self.assertEqual((compose.steps_of(first), compose.steps_of(second)), (16, 16))

    def test_a_line_said_in_fewer_notes(self) -> None:
        self.assertEqual(compose.thin(self.TUNE), "A4:4 E5:8 E5:4")
        self.assertEqual(compose.thin(self.TUNE, 8), "A4:16")
        self.assertEqual(compose.thin("R:2 C5:14"), "R:16")
        self.assertEqual(compose.steps_of(compose.thin("R:4 C5:4 R:4 D5:4")), 16)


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
        a.track("sub_round", lambda b: "E1:15")
        with self.assertRaisesRegex(ValueError, "sub_round, one bar 1: 15 steps"):
            a.build()

    def test_a_bad_song_is_refused(self) -> None:
        a = Arrangement("x", "X", 104, compose.ECHO_104)
        a.section("one", ["E"])
        a.track("tuba", lambda b: "E1:16")
        with self.assertRaisesRegex(ValueError, "no such instrument"):
            a.build()

    def test_an_instrument_the_owner_has_not_approved_is_refused(self) -> None:
        for inst, notes, name in (("sub_pure", "E1:16", "sub_pure"), ("lead", "E4:16", "lead"), ("kit_synth_crisp", "K:16", "kick_synth"),
                                  ("kit_deep_crisp", "C:16", "cym_crash"), ("kit_deep_rim", "S:16", "snare_rim"),
                                  ("grand", "stab_major@C3:16", "stab_major"), ("kit_deep_crisp", "Z:16", "riser"), ("piano_fm", "C4:16", "piano_fm"),
                                  ("kit_deep_crisp", "T:16", "tom_real")):
            a = Arrangement("x", "X", 104, compose.ECHO_104)
            a.section("one", ["E"])
            a.track(inst, lambda b, notes=notes: notes)
            with self.assertRaisesRegex(ValueError, f"'{name}.*not an instrument the owner approved", msg=inst):
                a.build()

    def test_a_mix_scales_tracks_by_name_and_only_keeps_bars_to_the_named_tracks(self) -> None:
        def song(mix: dict) -> dict:
            a = Arrangement("x", "X", 104, compose.ECHO_104)
            a.mix = mix
            a.section("one", ["E", "E", "E"])
            a.only({0, -1}, {"kick"})
            a.track("kit_deep_crisp", lambda b: "K:16", vol=0.8, name="kick")
            a.track("kit_deep_crisp", lambda b: "H:16", vol=0.5, name="hats")
            a.track("sub_round", lambda b: "E1:16", vol=0.6, name="sub")
            return a.build()
        plain = song({})
        self.assertEqual([t["notes"] for t in plain["tracks"]], [["K:16"] * 3, ["R:16", "H:16", "R:16"], ["R:16", "E1:16", "R:16"]])
        mixed = song({"hats": 0.5, "sub": 0})
        self.assertEqual([(t["name"], t["vol"]) for t in mixed["tracks"]], [("kick", 0.8), ("hats", 0.25)])
        with self.assertRaisesRegex(ValueError, "the mix names tracks that do not exist: \\['tuba'\\]"):
            song({"tuba": 1})

    def test_a_new_song_goes_through_the_clean_chain(self) -> None:
        a = Arrangement("x", "X", 104, compose.ECHO_104)
        a.section("one", ["E"])
        a.track("kit_real_fat", lambda b: "K+H:4 S+A:4 G+M:4 N+P+O+h:4")
        song = a.build()
        self.assertEqual(song["chain"], "clean")
        self.assertEqual(compose.unapproved(song), [])

    def test_an_instrument_on_trial_may_be_used_in_a_take(self) -> None:
        a = Arrangement("x", "X", 104, compose.ECHO_104)
        a.section("one", ["E"])
        a.track("kit_dnb_snip", lambda b: "K+S:4 I:4 j:8", pitch=-5)
        self.assertEqual(compose.unapproved(a.build()), [])


class Command(unittest.TestCase):
    def test_an_arrangement_becomes_a_song_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "small.py").write_text(SMALL, encoding="utf-8")
            (song,) = compose.load(tmp / "small.py")
            self.assertEqual(render.song_problems(song, "small"), [])
            self.assertEqual((song["swing"], len(song["tracks"])), (0.1, 2))          # the silent track is left out
            self.assertEqual([t["name"] for t in song["tracks"]], ["lambda", "sub"])  # a track is named after its function
            self.assertEqual([t["vol"] for t in song["tracks"]], [0.4, 0.3])          # level scales every track
            self.assertEqual(song["tracks"][1]["notes"], ["E1:12 R:4", "R:16"])
            text = compose.text_of(song)
            self.assertEqual(json.loads(text), song)
            self.assertEqual(text.count(b"\n"), 2 + 2 * 4)                           # a bar to a line
            self.assertEqual(compose.stale(tmp, tmp), ["small"])
            (tmp / "small.json").write_bytes(text)
            self.assertEqual(compose.stale(tmp, tmp), [])
            (tmp / "left_over.json").write_bytes(text)                               # a song file nothing makes
            self.assertEqual(compose.stale(tmp, tmp), ["left_over"])
            (tmp / "other.py").write_text(SMALL, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "each must be 'other' or 'other_<style>'"):
                compose.load(tmp / "other.py")

    def test_an_arrangement_may_give_a_song_and_its_versions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "small.py").write_text(TWO, encoding="utf-8")
            self.assertEqual([s["id"] for s in compose.load(tmp / "small.py")], ["small", "small_slow"])
            self.assertEqual(compose.stale(tmp, tmp), ["small", "small_slow"])
            (tmp / "small.py").write_text(TWO.replace("small_slow", "slow"), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "each must be 'small' or 'small_<style>'"):
                compose.load(tmp / "small.py")

    def test_the_repositorys_song_files_are_what_their_arrangements_give(self) -> None:
        self.assertEqual(compose.stale(), [], "run: python tools/audio/compose.py --all")


if __name__ == "__main__":
    unittest.main()
