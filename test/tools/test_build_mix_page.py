"""The mixing page (tools/review/build_mix_page.py) and the stems it is made of (render.render_stems)."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
sys.path.insert(0, str(ROOT / "tools/review"))
import build_mix_page
import compose
import render

SONG = {"version": 1, "id": "tiny", "title": "Tiny", "bpm": 120, "loop": True, "chain": "clean", "echo": compose.echo_at(120),
        "tracks": [{"inst": "kit_deep_crisp", "name": "kick", "vol": 0.8, "notes": ["K:4 K:4 K:4 K:4"] * 2},
                   {"inst": "sub_round", "name": "sub", "vol": 0.6, "duck": 0.6, "notes": ["A1:16", "F1:16"]},
                   {"inst": "vibes", "name": "tune", "vol": 0.3, "pan": 0.4, "echo": 0.4, "verb": 0.4, "notes": ["A4:8 C5:8", "F4:16"]}]}


class Stems(unittest.TestCase):
    def test_the_stems_add_up_to_the_song(self) -> None:
        names, stems = render.render_stems(SONG)
        self.assertEqual(names, ["kick", "sub", "tune"])
        whole = render.render_song(SONG)
        total = sum(stems)
        self.assertEqual(total.shape, whole.shape)
        self.assertLess(float(np.abs(total / np.abs(total).max() - whole / np.abs(whole).max()).max()), 1e-9)
        self.assertLessEqual(float(np.abs(total).max()), 0.9 + 1e-9)

    def test_the_bass_stem_ducks_under_the_kick_it_does_not_hold(self) -> None:
        _, ducked = render.render_stems(SONG)
        free = dict(SONG, tracks=[SONG["tracks"][0], {**SONG["tracks"][1], "duck": 0.0}, SONG["tracks"][2]])
        _, plain = render.render_stems(free)
        at_kick = slice(int(0.5 * 48000) + 480, int(0.5 * 48000) + 1920)
        self.assertLess(float(np.abs(ducked[1][:, at_kick]).max()), float(np.abs(plain[1][:, at_kick]).max()) * 0.7)

    def test_a_song_shorter_than_its_own_tail_still_gives_stems(self) -> None:
        short = dict(SONG, tracks=[dict(tr, notes=tr["notes"][:1]) for tr in SONG["tracks"]])
        _, stems = render.render_stems(short)
        self.assertEqual(stems[0].shape[1], 2 * 48000)

    def test_stems_are_for_clean_loops(self) -> None:
        with self.assertRaisesRegex(ValueError, "looping songs on the clean chain"):
            render.render_stems(dict(SONG, loop=False))


class Page(unittest.TestCase):
    def test_a_page_is_the_document_and_a_sound_a_track(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "tiny.json").write_text(json.dumps(SONG), encoding="utf-8")
            page = build_mix_page.build({"title": "Mix <one>", "intro": "First.\n\nSecond.", "songs": [{"song": str(tmp / "tiny.json"), "text": "About it."}]},
                                        "mix", tmp / "pages")
            html = page.read_text(encoding="utf-8")
            self.assertTrue(html.startswith("<!DOCTYPE html>"))
            self.assertIn("<title>Mix &lt;one></title>", html)
            self.assertNotIn("__DATA__", html)
            data = json.loads(re.search(r"const DATA = (\{.*\});\n", html).group(1).replace("<\\/", "</"))
            self.assertEqual(data["choices"], ["Candidate for the game", "Rework", "Scrap"])
            (song,) = data["songs"]
            self.assertEqual((song["id"], song["heading"], song["seconds"]), ("tiny", "Tiny", 4.0))
            self.assertEqual([(t["name"], t["group"], t["pan"]) for t in song["tracks"]],
                             [("kick", "Drums", 0.0), ("sub", "Bass", 0.0), ("tune", "Everything else", 0.4)])
            packed = (page.parent / song["file"]).read_bytes()
            self.assertEqual(song["pilot"]["at"], 0)
            self.assertEqual(song["pilot"]["size"] + sum(t["size"] for t in song["tracks"]), len(packed))
            for t in song["tracks"]:
                self.assertGreater(t["size"], 2000, t["name"])
                self.assertIn(packed[t["at"]], (0xFF, ord("I")), t["name"])          # every track starts on an MP3 frame or tag
            listed = json.loads((page.parent / "files.json").read_text(encoding="utf-8"))
            self.assertEqual(sorted(f["as"] for f in listed), ["index.html", "stems/tiny.mp3"])

    def test_a_track_is_the_loop_with_its_other_end_on_each_side_and_the_pilot_marks_its_start(self) -> None:
        x = np.arange(2 * 48000, dtype=float).reshape(1, -1).repeat(2, axis=0)
        w = build_mix_page.wrapped(x)
        p = int(build_mix_page.PAD * 48000)
        self.assertEqual(w.shape[1], x.shape[1] + 2 * p)
        self.assertEqual((w[0, 0], w[0, p], w[0, -1]), (x[0, -p], x[0, 0], x[0, p - 1]))
        raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "mp3", "-i", "-", "-f", "f32le", "-ac", "1", "-"],
                             input=build_mix_page.pilot(), capture_output=True, check=True).stdout
        click = np.abs(np.frombuffer(raw, "<f4"))
        self.assertTrue(build_mix_page.PAD <= click.argmax() / build_mix_page.RATE < build_mix_page.PAD + 0.08)       # the click, late by the decoder's own delay at most
        html = build_mix_page.TEMPLATE.read_text(encoding="utf-8")
        self.assertIn("src.loopStart = c.zero", html)
        self.assertIn("song.pilot.at", html)

    def test_what_is_missing_is_said(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(build_mix_page.MixError, "no 'songs'"):
                build_mix_page.build({"title": "x", "intro": "y"}, "mix", Path(tmp))
            with self.assertRaisesRegex(build_mix_page.MixError, "missing.json"):
                build_mix_page.build({"title": "x", "intro": "y", "songs": [{"song": str(Path(tmp) / "missing.json")}]}, "mix", Path(tmp))
            self.assertEqual(build_mix_page.main([str(Path(tmp) / "none.json")]), 1)


if __name__ == "__main__":
    unittest.main()
