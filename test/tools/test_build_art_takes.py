"""The art takes page: where a take is pasted, how the screenshot is cut, the font sample, and that the
result builds with the approval-page builder."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/review"))
import build_art_takes as bat


def solid(w: int, h: int, rgba: tuple[int, int, int, int]) -> np.ndarray:
    p = np.zeros((h, w, 4), dtype=np.uint8)
    p[:, :] = rgba
    return p


class Cut(unittest.TestCase):
    def test_the_cut_holds_the_ship_and_stays_inside(self) -> None:
        self.assertEqual(bat.window((212, 211), (424, 240)), (84, 16))
        self.assertEqual(bat.window((10, 10), (424, 240)), (0, 0))
        self.assertEqual(bat.window((420, 100), (424, 240)), (168, 0))
        self.assertEqual(bat.window((128, 168), (256, 224)), (0, 0))
        with self.assertRaises(bat.TakesError):
            bat.window((0, 0), (200, 224))

    def test_the_sprite_is_centered_where_the_ship_was(self) -> None:
        shot = solid(424, 240, (0, 0, 255, 255))
        sprite = solid(33, 33, (255, 0, 0, 255))
        sprite[0, 0] = (0, 0, 0, 0)                       # an absent pixel leaves the screenshot showing
        out = bat.in_game(shot, sprite, (212, 211))
        self.assertEqual(out.shape, (224, 256, 4))
        red = np.argwhere(out[..., 0] == 255)
        self.assertEqual(red.min(axis=0).tolist(), [211 - 16 - 16, 212 - 84 - 16])
        self.assertEqual(red.max(axis=0).tolist(), [211 - 16 + 16, 212 - 84 + 16])
        self.assertEqual(len(red), 33 * 33 - 1)
        self.assertEqual(int(shot[..., 0].max()), 0, "the screenshot itself is not drawn on")

    def test_a_sprite_over_the_edge_is_cut_not_an_error(self) -> None:
        out = bat.in_game(solid(256, 224, (0, 0, 0, 255)), solid(9, 9, (255, 255, 255, 255)), (255, 223))
        self.assertEqual(int((out[..., 0] == 255).sum()), 25)


class Text(unittest.TestCase):
    LAYOUT = {"cell": [8, 10], "columns": 2, "advance": 8, "chars": "AB"}

    def sheet(self) -> np.ndarray:
        s = solid(16, 10, (0, 0, 0, 0))
        s[0:9, 0:7] = (255, 0, 0, 255)                     # A
        s[0:9, 8:15] = (0, 255, 0, 255)                    # B
        return s

    def test_lines_are_set_from_the_sheet_on_the_panel_color(self) -> None:
        out = bat.set_text(["AB", "B A"], self.sheet(), self.LAYOUT, margin=4)
        self.assertEqual(out.shape, (2 * 12 + 8, 3 * 8 + 8, 4))
        self.assertEqual(out[0, 0].tolist(), list(bat.PANEL))
        self.assertEqual(out[4, 4].tolist(), [255, 0, 0, 255])
        self.assertEqual(out[4, 12].tolist(), [0, 255, 0, 255])
        self.assertEqual(out[16, 4].tolist(), [0, 255, 0, 255])
        self.assertEqual(out[16, 12].tolist(), list(bat.PANEL), "a space draws nothing")
        self.assertEqual(out[16, 20].tolist(), [255, 0, 0, 255])

    def test_a_character_the_font_lacks_is_an_error(self) -> None:
        with self.assertRaisesRegex(bat.TakesError, "no character 'c'"):
            bat.set_text(["ABc"], self.sheet(), self.LAYOUT)


class Page(unittest.TestCase):
    def test_a_page_with_a_made_take_an_unmade_take_and_a_font(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bat.save(solid(424, 240, (0, 0, 80, 255)), root / "shot.png")
            (root / "shot.json").write_text(json.dumps({"ship": [212, 211]}), encoding="utf-8")
            bat.save(solid(33, 33, (255, 255, 255, 255)), root / "take.png")
            bat.save(Text().sheet(), root / "font.png")
            (root / "font.json").write_text(json.dumps({**Text.LAYOUT, "image": "font.png"}), encoding="utf-8")
            desc = {"title": "Takes", "intro": "Words.", "screenshot": "shot.png",
                    "takes": [{"id": "T1", "heading": "Made", "text": "x", "image": "take.png"},
                              {"id": "T2", "heading": "Paid", "text": "Cost: $0.05. Balance: $4.50.", "image": None, "choices": ["Yes", "No"]},
                              {"id": "T3", "heading": "Not there yet", "text": "x", "image": "missing.png"}],
                    "cards": [{"id": "R", "heading": "Route", "choices": ["A", "B"]}],
                    "font": {"id": "F", "heading": "Font", "text": "x", "layout": "font.json", "sample": ["AB"], "choices": ["Approve", "Reject"]}}
            out = root / "page"
            made = bat.description(desc, out, root)
            self.assertEqual([c["id"] for c in made["cards"]], ["T1", "T2", "T3", "R", "F"])
            self.assertEqual(len(made["cards"][0]["images"]), 2)
            self.assertNotIn("images", made["cards"][1])
            self.assertNotIn("images", made["cards"][2])
            self.assertEqual(made["cards"][1]["choices"], ["Yes", "No"])
            with Image.open(out / "img/T1_in_game.png") as im:
                self.assertEqual(im.size, (256, 224))
            page = bat.build_page.build(made, out)
            self.assertIn("Cost: $0.05. Balance: $4.50.", page)
            self.assertEqual(page.count("data:image/png"), 8, "four pictures, each at x1 and x4")

    def test_the_command_writes_the_page_and_explains_a_bad_description(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            good, bad = Path(tmp) / "good.json", Path(tmp) / "bad.json"
            good.write_text(json.dumps({"title": "T", "takes": [{"id": "A", "heading": "h", "image": None}]}), encoding="utf-8")
            bad.write_text(json.dumps({"takes": [{"id": "A", "heading": "h", "image": None}]}), encoding="utf-8")
            text = io.StringIO()
            with contextlib.redirect_stdout(text):
                self.assertEqual(bat.main([str(good), "--out", tmp]), 0)
                self.assertEqual(bat.main([str(bad), "--out", tmp]), 1)
            self.assertTrue((Path(tmp) / "good/index.html").is_file())
            self.assertTrue((Path(tmp) / "good/description.json").is_file())
            self.assertIn("Cannot build the page", text.getvalue())

    def test_the_phase_c_description_is_complete(self) -> None:
        desc = json.loads((ROOT / "tools/review/pages/phase-c-art.json").read_text(encoding="utf-8"))
        self.assertEqual([t["id"] for t in desc["takes"]], ["T1", "T2", "T3a", "T3b", "T3c", "T3d"])
        paid = desc["takes"][2]["text"]
        self.assertIn("Cost: $0.20", paid)
        self.assertIn("Balance", paid)
        layout = json.loads((ROOT / desc["font"]["layout"]).read_text(encoding="utf-8"))
        for line in desc["font"]["sample"]:
            self.assertLessEqual(len(line), 32, "a line of the 256-wide screen")
            self.assertTrue(all(c == " " or c in layout["chars"] for c in line), line)


if __name__ == "__main__":
    unittest.main()
