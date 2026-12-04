"""The tools around the sound tool: the capture of the browser game's sound (its parts that need no browser) and
the page of sounds (docs/designs/phase-b.md sections 4.4 and 5)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
sys.path.insert(0, str(ROOT / "tools/review"))
import build_audio_page
import build_page
import engine
import legacy_capture
import render

FIXTURE = ROOT / "test/tools/fixtures/audio/legacy_songs.json"
FIXED = "test/tools/fixtures/audio/fixed_short.json"


class Capture(unittest.TestCase):
    def test_the_page_carries_its_settings_and_never_touches_the_old_file(self) -> None:
        text = legacy_capture.page({"seed": 1992, "rate": 48000, "sfx": ["shoot"], "songs": [], "custom": {}})
        self.assertNotIn("__CONFIG__", text)
        self.assertIn('"seed": 1992', text)
        self.assertIn("OfflineAudioContext", text)
        self.assertTrue(legacy_capture.LEGACY_JS.is_file())

    def test_a_song_survives_the_trip_to_the_old_engine_and_back(self) -> None:
        songs = json.loads(FIXTURE.read_text(encoding="utf-8"))["songs"]
        for name, song in songs.items():
            old = legacy_capture.from_song(song)
            self.assertIsInstance(old["tracks"][0]["notes"], str)
            back = legacy_capture.to_song(name, old)
            self.assertEqual([render.tokens(t) for t in back["tracks"]], [render.tokens(t) for t in song["tracks"]], name)
            self.assertEqual(back["tracks"][0].get("bend_t"), song["tracks"][0].get("bend_t"))
        hoover = [t for t in legacy_capture.from_song(songs["mission"])["tracks"] if t["inst"] == "hoover"][0]
        self.assertEqual((hoover["bend"], hoover["bendT"]), (-12, 0.12))
        self.assertNotIn("bend_t", hoover)

    def test_a_bar_is_a_line(self) -> None:
        song = legacy_capture.to_song("x", {"step": 0.1, "loop": True, "tracks": [{"inst": "sub", "notes": "D2:12 D3:4 C2:16 R"}]})
        self.assertEqual(song["tracks"][0]["notes"], ["D2:12 D3:4", "C2:16", "R:1"])

    def test_match_measures_level_likeness_and_shift(self) -> None:
        x = np.sin(np.arange(4800) / 7.0)
        same = legacy_capture.match(x, x)
        self.assertAlmostEqual(same["level_db"], 0.0)
        self.assertAlmostEqual(same["corr"], 1.0)
        self.assertEqual(same["shift"], 0)
        late = legacy_capture.match(x, np.concatenate([np.zeros(2), x * 0.5]))
        self.assertEqual(late["shift"], 2)
        self.assertAlmostEqual(late["level_db"], 6.02, places=1)
        self.assertEqual(legacy_capture.match(x, np.concatenate([np.zeros(288), x]), lead=288)["shift"], 0)

    def test_what_the_page_posts_is_stored_as_sound_or_as_a_sample(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            body = np.array([0.0, 0.0, 0.5, -0.5], dtype="<f4").tobytes()
            path = legacy_capture.save("sfx/pip.f32", body, 2, out)
            self.assertEqual(path, out / "sfx/pip.wav")
            self.assertEqual(render.read_wav(path)[0].shape, (2, 2))
            self.assertEqual(legacy_capture.save("bank/6.f32", body, 1, out), out / "bank/lead.npy")
            self.assertEqual(np.load(out / "bank/lead.npy").tolist(), [0.0, 0.0, 0.5, -0.5])
            legacy_capture.save("songs.json", b"{}", 1, out)
            self.assertEqual((out / "songs.json").read_bytes(), b"{}")

    def test_the_old_songs_come_from_the_fixture_when_nothing_is_captured(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(sorted(legacy_capture.legacy_songs(Path(tmp) / "none.json")),
                             ["base", "boss", "gameover", "mission", "stage", "title", "victory"])


class AudioPage(unittest.TestCase):
    def test_each_kind_of_take_becomes_a_sound_on_the_page(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            legacy = tmp / "legacy"
            render.write_wav(np.concatenate([np.full((2, 4800), 0.25), np.zeros((2, 48000))], axis=1), legacy / "sfx/shoot.wav", False)
            desc = {"title": "Sounds", "intro": "Listen.", "cards": [
                {"id": "S1", "heading": "Shot", "takes": [{"sfx": "shoot", "caption": "New"}, {"legacy": "sfx/shoot.wav", "caption": "Old"}],
                 "choices": ["Same", "Different"]},
                {"id": "S2", "heading": "Beam", "takes": [{"sfx": "beam", "variant": 2}]},
                {"id": "M1", "heading": "Song", "takes": [{"song": FIXED, "caption": "Loop"}, {"song": FIXED, "repeat": 2},
                                                          {"song": FIXED, "once": True, "seconds": 2}]},
                {"id": "T1", "heading": "Numbers", "table": {"columns": ["a"], "rows": [["1"]]}}]}
            plain = build_audio_page.expand(desc, tmp / "media", legacy)
            audio = plain["cards"][0]["audio"]
            self.assertEqual([a["path"] for a in audio], ["S1_1.wav", "S1_2.wav"])
            self.assertTrue(audio[0]["caption"].startswith("New ("))
            old, _ = render.read_wav(tmp / "media/S1_2.wav")
            self.assertLess(old.shape[1], 4800 + 1000)                       # the captured silence is cut off
            song = plain["cards"][2]["audio"]
            self.assertEqual([a["path"] for a in song], ["M1_1.mp3", "M1_2.mp3", "M1_3.wav"])
            self.assertIn("(9.2 s)", song[1]["caption"])                     # the loop twice
            self.assertIn("(2.0 s)", song[2]["caption"])
            self.assertEqual(plain["cards"][3], desc["cards"][3])
            html = build_page.build(plain, tmp / "media")
            self.assertEqual(html.count("<audio"), 6)
            self.assertIn("data:audio/mpeg;base64,", html)

    def test_the_command_writes_the_page(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "first.json").write_text(json.dumps({"title": "T", "cards": [
                {"id": "A", "heading": "h", "takes": [{"sfx": "move"}, {"song": "legacy:stage", "seconds": 1}]}]}), encoding="utf-8")
            self.assertEqual(build_audio_page.main([str(tmp / "first.json"), "--out", str(tmp / "pages")]), 0)
            self.assertIn("<audio", (tmp / "pages/first/index.html").read_text(encoding="utf-8"))
            self.assertTrue((tmp / "pages/first/media/description.json").is_file())

    def test_a_bad_take_is_explained(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for take, want in (({"sfx": "nope"}, "no effect named"), ({"legacy": "sfx/none.wav"}, "not captured yet"),
                               ({"song": "legacy:nope"}, "no song named"), ({"song": "data/none.json"}, "none.json"),
                               ({"file": "x"}, "one of sfx, song")):
                with self.assertRaisesRegex(build_page.PageError, want):
                    build_audio_page.expand({"title": "T", "cards": [{"id": "A", "heading": "h", "takes": [take]}]},
                                            Path(tmp) / "media", Path(tmp))

    def test_a_burst_plays_a_guns_sound_again_and_again_a_tenth_of_a_second_apart(self) -> None:
        doc = build_audio_page.render.load_sfx()
        one = build_audio_page.take_sound({"sfx": "shoot"}, doc, Path("none"))
        many = build_audio_page.take_sound({"sfx": "shoot", "burst": 5}, doc, Path("none"))
        gap = int(build_audio_page.BURST_GAP * build_audio_page.engine.SR)
        self.assertEqual(many.shape[1], one.shape[1] + 4 * gap)
        self.assertGreater(float(abs(many[:, 4 * gap:]).max()), 0.0)

    def test_cut_fades_to_nothing(self) -> None:
        x = build_audio_page.cut(np.ones((2, engine.SR * 5)), 3)
        self.assertEqual(x.shape[1], engine.SR * 3)
        self.assertEqual(float(x[0, -1]), 0.0)
        self.assertEqual(float(x[0, engine.SR - 1]), 1.0)


if __name__ == "__main__":
    unittest.main()
