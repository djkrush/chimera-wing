"""The approval-page builder: a sample description builds one self-contained page with each card kind."""
import json
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/review"))
import build_page


def tiny_png(path: Path, w: int = 3, h: int = 2) -> None:
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    rows = b"".join(b"\x00" + b"\xff\x00\x00\xff" * w for _ in range(h))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def tiny_wav(path: Path) -> None:
    data = b"\x00\x00" * 8
    path.write_bytes(b"RIFF" + struct.pack("<I", 36 + len(data)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 16000, 2, 16)
                     + b"data" + struct.pack("<I", len(data)) + data)


class BuildPage(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        tiny_png(self.dir / "ship.png")
        tiny_wav(self.dir / "shot.wav")
        self.desc = {"title": "Sample <page>", "intro": "First paragraph.\n\nSecond paragraph.", "cards": [
            {"id": "A1", "heading": "A picture", "text": "Costs $0.05.", "images": [{"path": "ship.png", "caption": "Take one"}],
             "choices": ["Approve", "Reject"]},
            {"id": "A2", "heading": "A sound", "audio": ["shot.wav"], "choices": ["Approve", "Reject"]},
            {"id": "A3", "heading": "A table", "table": {"columns": ["Idea", "Place"], "rows": [["Jukebox", "After the milestone"]]},
             "choices": ["Agree", "Change"]},
            {"id": "A4", "heading": "Words only", "text": "Nothing to choose."}]}

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_each_card_kind_is_built(self) -> None:
        page = build_page.build(self.desc, self.dir)
        self.assertTrue(page.startswith("<!DOCTYPE html>"))
        self.assertIn("<title>Sample &lt;page&gt;</title>", page)
        self.assertEqual(page.count('<section class="card" data-card='), 4)
        self.assertIn('width="3" height="2"', page)    # x1
        self.assertIn('width="12" height="8"', page)   # x4
        self.assertIn("data:audio/wav;base64,", page)
        self.assertIn("<td>Jukebox</td>", page)
        self.assertIn('name="choice-A1"', page)
        self.assertNotIn('name="choice-A4"', page)
        self.assertNotIn("{{", page)

    def test_a_picture_may_name_its_own_enlargement(self) -> None:
        twice = build_page.images_html([{"path": "ship.png", "caption": "wide", "scale": 2}], self.dir)
        self.assertIn('width="6" height="4"', twice)
        self.assertIn("(x1 and x2)", twice)
        once = build_page.images_html([{"path": "ship.png", "scale": 1}], self.dir)
        self.assertEqual(once.count("<img "), 1)
        self.assertIn("(x1)", once)

    def test_the_page_is_self_contained(self) -> None:
        page = build_page.build(self.desc, self.dir)
        self.assertNotIn('src="ship.png"', page)
        self.assertNotIn('src="http', page)

    def test_the_command_writes_the_file(self) -> None:
        (self.dir / "sample.json").write_text(json.dumps(self.desc), encoding="utf-8")
        code = build_page.main([str(self.dir / "sample.json"), "--out", str(self.dir / "pages")])
        self.assertEqual(code, 0)
        self.assertTrue((self.dir / "pages/sample/index.html").is_file())

    def test_mistakes_are_named(self) -> None:
        for bad, word in (({"cards": []}, "title"),
                          ({"title": "t", "cards": [{"id": "x", "heading": "h", "images": [], "table": {}}]}, "one of"),
                          ({"title": "t", "cards": [{"id": "x", "heading": "h"}, {"id": "x", "heading": "h"}]}, "share an id"),
                          ({"title": "t", "cards": [{"id": "x", "heading": "h", "images": ["none.png"]}]}, "no such file"),
                          ({"title": "t", "cards": [{"id": "x", "heading": "h", "table": {"columns": ["a"], "rows": [["1", "2"]]}}]}, "cells")):
            with self.assertRaises(build_page.PageError) as caught:
                build_page.build(bad, self.dir)
            self.assertIn(word, str(caught.exception))


if __name__ == "__main__":
    unittest.main()
