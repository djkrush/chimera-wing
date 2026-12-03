"""Song ideas and the styles that play them (tools/audio/styles.py), the repository's own ideas, and the
measuring tool (tools/audio/measure.py)."""
import dataclasses
import importlib.util
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
import compose
import hifi
import measure
import render
import styles
from styles import Idea

IDEA = Idea(
    id="probe", title="Probe", home="E", minor=True, bpm=110,
    chords=("Em", "C", "D", "Bm"), turn=("G", "D", "A", "B"),
    motif=("E5:4 G5:4 B5:4 A5:4", "E5:4 G5:4 C6:8", "D5:4 F#5:4 A5:4 G5:4", "F#5:8 D5:4 B4:4"),
    answer=("B5:4 A5:4 G5:4 E5:4", "C6:8 G5:4 E5:4", "A5:4 F#5:4 D5:4 F#5:4", "B4:16"),
    bass=("LLHLL.HLLHLL.HLH", "L.HLLFHLLHLLSHLH"), riff="..x..x....x..x..",
    beat=(dict(K="x.....x...x.....", S="....x.......x..."), dict(K="x..x......x.....", S="....x.......x...")))
BASSES = set(hifi.APPROVED["Deep sub bass"] + hifi.APPROVED["Moving bass"])
DRUM_STYLES = ("breakbeat", "downtempo", "progressive", "trance", "techno", "dnb")


def repository_ideas() -> list[Idea]:
    out = []
    for path in sorted(compose.ARRANGEMENTS.glob("*.py")):
        spec = importlib.util.spec_from_file_location(f"idea_{path.stem}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        out.append(module.IDEA)
    return out


class Ideas(unittest.TestCase):
    def test_a_sound_idea_has_no_problems(self) -> None:
        self.assertEqual(IDEA.problems(), [])

    def test_each_rule_is_checked(self) -> None:
        for change, want in (
                (dict(id="Bad Id"), "the id is"), (dict(home="F#"), "training tracks"), (dict(home="H"), "note name"),
                (dict(bpm=140), "bpm must be"), (dict(chords=("Em", "C", "D")), "chords must be four"),
                (dict(turn=("Em", "C", "D", "X9")), "turn must be four"), (dict(motif=IDEA.motif[:3]), "motif must be four bars"),
                (dict(motif=("E5:4",) + IDEA.motif[1:]), "motif bar 1 is 4 steps"), (dict(answer=("E7:16",) + IDEA.answer[1:]), "answer bar 1 leaves"),
                (dict(answer=IDEA.motif), "must differ"), (dict(bass=("LLHL", "LLHL")), "bass must be"),
                (dict(bass=(".LHLLLHLLHLLLHLH", "LLHLLLHLLHLLLHLH")), "bass must be"), (dict(riff="x..............."), "riff must be"),
                (dict(beat=(IDEA.beat[0],)), "beat must be two bars"),
                (dict(beat=(dict(K="x...............", S="..x.........x..."), IDEA.beat[1])), "snare on steps 5 and 13"),
                (dict(beat=(dict(K="x.x.x.x.x.......", S="....x.......x..."), IDEA.beat[1])), "minimal"),
                (dict(beat=(dict(K="x...............", S="....x.......x...", G="..x............."), IDEA.beat[1])), "beat must be two bars"),
                (dict(sounds={"melody": "piano_fm"}), "sounds['melody']"),
                (dict(sounds={"kick": "kick_synth"}), "sounds['kick']"), (dict(sounds={"melody": "pad_saw"}), "sounds['melody']"),
                (dict(sounds={"tuba": "grand"}), "sounds['tuba']"), (dict(sounds={"kit": "kit_house"}), "sounds['kit']")):
            bad = dataclasses.replace(IDEA, **change).problems()
            self.assertTrue(any(want in p for p in bad), f"{change}: {bad}")

    def test_a_bad_idea_is_refused_by_every_style(self) -> None:
        for style in styles.STYLES.values():
            with self.assertRaisesRegex(ValueError, "the idea 'probe'.*bpm"):
                style(dataclasses.replace(IDEA, bpm=90))

    def test_the_bass_note_sits_where_a_sub_is_felt(self) -> None:
        self.assertEqual([styles.low(c) for c in ("E", "Am", "D#", "D", "C7", "G")], ["E1", "A1", "D#2", "D2", "C2", "G1"])
        self.assertEqual(styles.voicing("Am", 1), "C4+E4+A4")

    def test_helpers(self) -> None:
        self.assertEqual(styles.halve("LLHLL.HLLHLL.HLH"), "L-H-L-H-L-L-..L-")
        self.assertEqual(styles.shaped("E1", "L-H-..l-"), "E1:2 E2:2 R:1 R:1 E1:2:55")
        self.assertEqual(styles.without("LLHL", (0, 2)), ".L.L")
        self.assertEqual(styles.pick(IDEA, "x", [1, 2, 3]), styles.pick(IDEA, "x", [1, 2, 3]))
        self.assertEqual(styles.held(("A", "B"), 2), ["A", "A", "B", "B"])


class Styles(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.songs = {name: fn(IDEA) for name, fn in styles.STYLES.items()}

    def test_every_style_gives_a_sound_looping_song_of_approved_instruments(self) -> None:
        for name, song in self.songs.items():
            self.assertEqual(song["id"], "probe" if name == "breakbeat" else f"probe_{name}")
            self.assertEqual(render.song_problems(song), [], name)
            self.assertEqual(compose.unapproved(song), [], name)
            self.assertEqual((song["loop"], song["chain"]), (True, "clean"), name)
            self.assertEqual(render.song_steps(song) % (16 * 8), 0, name)
            seconds = render.song_steps(song) * render.step_of(song)
            self.assertTrue(100 < seconds < 170, f"{name}: {seconds:.0f} s")

    def test_the_tempos_are_the_styles(self) -> None:
        bpm = {name: song["bpm"] for name, song in self.songs.items()}
        self.assertEqual((bpm["breakbeat"], bpm["downtempo"], bpm["ambient"], bpm["trance"], bpm["techno"], bpm["dnb"]), (110, 88, 73, 128, 130, 160))
        self.assertTrue(122 <= bpm["progressive"] <= 126)

    def test_nothing_is_driven_and_every_bass_ducks_under_the_kick(self) -> None:
        for name, song in self.songs.items():
            for tr in song["tracks"]:
                self.assertNotIn("drive", tr, name)
                if tr["inst"] in BASSES and name in DRUM_STYLES:
                    self.assertTrue(0.5 <= tr.get("duck", 0) <= 0.7, f"{name} {tr['inst']}")
                    self.assertNotIn("echo", tr, name)

    def test_each_drum_track_is_minimal_and_together_they_are_the_beat(self) -> None:
        for name in DRUM_STYLES:
            drum_tracks = [tr for tr in self.songs[name]["tracks"] if tr["inst"] in render.KITS]
            self.assertGreaterEqual(len(drum_tracks), 4, name)
            for tr in drum_tracks:
                letters = {n for tok in render.tokens(tr) for n in tok.split(":")[0].split("+")} - {"R"}
                self.assertLessEqual(len(letters), 2, f"{name}: one track plays {sorted(letters)}")
        self.assertFalse(any(tok.startswith(("K", "S")) for tr in self.songs["ambient"]["tracks"] if tr["inst"] in render.KITS
                             for tok in render.tokens(tr)), "ambient has no kick or snare")

    def test_a_song_starts_on_a_solid_beat_and_its_bridge_has_no_drums(self) -> None:
        for name in DRUM_STYLES:
            song = self.songs[name]
            first = [tr["notes"][0] for tr in song["tracks"] if tr["inst"] in render.KITS]
            self.assertTrue(any(bar.startswith("K:1") for bar in first), f"{name}: no kick on the first step")
            quiet = [i for i in range(len(song["tracks"][0]["notes"]))
                     if all(tr["notes"][i] == "R:16" for tr in song["tracks"] if tr["inst"] in render.KITS)]
            self.assertGreaterEqual(len(quiet), 6, f"{name}: a bridge without drums")
            self.assertGreater(min(quiet), 15, name)

    def test_the_breaks_drums_are_played_low_and_nothing_is_a_fill(self) -> None:
        for tr in self.songs["breakbeat"]["tracks"]:
            if tr["inst"] in render.KITS:
                self.assertEqual(tr["pitch"], styles.BREAK_PITCH)
        for name in DRUM_STYLES:
            for tr in self.songs[name]["tracks"]:
                if tr["inst"] in render.KITS:
                    for bar in tr["notes"]:
                        self.assertNotRegex(bar, r"S:1(:\d+)? S:1", f"{name}: a snare roll")

    def test_chords_are_never_piano_stabs(self) -> None:
        for name, song in self.songs.items():
            for tr in song["tracks"]:
                if tr["inst"] == "grand":
                    self.assertFalse(any("+" in bar for bar in tr["notes"]), f"{name}: piano chords")

    def test_the_idea_is_in_every_version(self) -> None:
        for name, song in self.songs.items():
            text = " ".join(" ".join(tr["notes"]) for tr in song["tracks"])
            hold = 2 if name in ("ambient", "dnb") else 1
            first = IDEA.motif[0] if hold == 1 else compose.stretch(IDEA.motif[0])[0]
            self.assertIn(first, text, f"{name}: the tune")
            self.assertIn("E1:", text, f"{name}: the bass on the home note")

    def test_the_sounds_an_idea_names_are_used_by_its_breakbeat_song(self) -> None:
        song = styles.breakbeat(dataclasses.replace(IDEA, sounds={"kick": "kick_real", "snare": "snare_fat", "bass": "bass_fm", "melody": "vibes"}))
        insts = {tr["inst"] for tr in song["tracks"]}
        self.assertTrue({"kit_real_fat", "bass_fm", "vibes", "sub_round"} <= insts)
        whole = styles.breakbeat(dataclasses.replace(IDEA, sounds={"kit": "kit_dust"}))
        self.assertEqual(whole["tracks"][0]["inst"], "kit_dust")

    def test_two_ideas_in_one_style_differ_and_one_idea_is_the_same_twice(self) -> None:
        other = dataclasses.replace(IDEA, id="probe_two", motif=IDEA.answer, answer=IDEA.motif)
        self.assertNotEqual(styles.breakbeat(IDEA)["tracks"], styles.breakbeat(other)["tracks"])
        self.assertEqual(compose.text_of(styles.dnb(IDEA)), compose.text_of(styles.dnb(IDEA)))

    def test_versions_are_the_breakbeat_song_and_the_styles_asked_for(self) -> None:
        self.assertEqual([s["id"] for s in styles.versions(IDEA, ["ambient"])], ["probe", "probe_ambient"])
        self.assertEqual(len(styles.versions(IDEA)), 7)


class Repository(unittest.TestCase):
    def test_every_arrangement_is_an_idea_without_problems(self) -> None:
        for idea in repository_ideas():
            self.assertEqual(idea.problems(), [], idea.id)

    def test_no_two_ideas_are_alike(self) -> None:
        ideas = repository_ideas()
        for i, a in enumerate(ideas):
            for b in ideas[i + 1:]:
                differ = sum([a.home != b.home, a.minor != b.minor, abs(a.bpm - b.bpm) >= 4, a.bass != b.bass, a.riff != b.riff,
                              a.chords != b.chords])
                self.assertGreaterEqual(differ, 3, f"{a.id} and {b.id}")
                self.assertEqual(set(a.motif) & set(b.motif), set(), f"{a.id} and {b.id} share a bar of tune")
                self.assertNotEqual(a.beat, b.beat, f"{a.id} and {b.id} share a break")


class Measuring(unittest.TestCase):
    def song(self, vol: float, bars: int = 16) -> dict:
        return {"version": 1, "id": "x", "bpm": 120, "loop": True, "chain": "clean", "echo": compose.echo_at(120),
                "tracks": [{"inst": "sub_round", "vol": vol, "notes": ["A1:16"] * bars},
                           {"inst": "grand", "vol": vol / 3, "notes": ["R:16"] * 8 + ["A3+C4+E4:8 R:8"] * (bars - 8)}]}

    def test_levels_by_band(self) -> None:
        t = np.arange(48000) / 48000
        levels = measure.band_levels(np.tile(0.5 * np.sin(2 * np.pi * 55 * t), (2, 1)))
        self.assertAlmostEqual(levels["sub"], 20 * np.log10(0.5 / np.sqrt(2)), places=1)
        self.assertLess(levels["mid"], -100)

    def test_a_song_is_measured_every_eight_bars(self) -> None:
        rows, bad = measure.measure(self.song(1.4))
        self.assertEqual([r["bar"] for r in rows], [1, 9])
        self.assertGreater(rows[1]["lowmid"], rows[0]["lowmid"] + 10)
        self.assertEqual(bad, [])

    def test_what_is_wrong_is_said(self) -> None:
        self.assertTrue(any("is low" in p for p in measure.measure(self.song(0.1))[1]))
        self.assertTrue(any("turned down" in p for p in measure.measure(self.song(6.0))[1]))
        same = self.song(1.4, 24)
        same["tracks"][1]["notes"] = ["R:16"] * 24
        self.assertTrue(any("the same as the bars before" in p for p in measure.measure(same)[1]))

    def test_the_repositorys_songs_have_no_problems(self) -> None:
        for path in sorted(render.SONG_DIR.glob("*.json")):
            if "_" in path.stem.removeprefix("take_"):          # the versions are measured for the page, not on every run
                continue
            self.assertEqual(measure.measure(render.load_song(path))[1], [], path.stem)


if __name__ == "__main__":
    unittest.main()
