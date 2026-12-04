"""The import of the browser game's pictures: what it asks for, what it serves, what it writes. The browser
itself is not run here; `python tools/legacy_export/import.py` is the command that does."""
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("legacy_import", ROOT / "tools/legacy_export/import.py")
li = importlib.util.module_from_spec(spec)
spec.loader.exec_module(li)


def png(pixels: np.ndarray) -> bytes:
    out = io.BytesIO()
    Image.fromarray(pixels, "RGBA").save(out, "PNG")
    return out.getvalue()


def solid(w: int, h: int, rgba: tuple[int, int, int, int]) -> np.ndarray:
    p = np.zeros((h, w, 4), dtype=np.uint8)
    p[:, :] = rgba
    return p


class Manifest(unittest.TestCase):
    def test_earths_pictures(self) -> None:
        m = li.manifest()
        self.assertEqual(len(m), 47)
        self.assertEqual(sum(1 for n in m if n.startswith("ships/")), 18)
        self.assertEqual(sum(1 for n in m if n.startswith("enemies/")), 28)
        for name in ("ships/chimera_fighter_top", "ships/chimera_battloid_top_bank_l2", "ships/chimera_guardian_side",
                     "enemies/sam_top_1", "enemies/heavy_side_0", "font/legacy_font"):
            self.assertIn(name, m)
        self.assertTrue(all(note for note in m.values()))

    def test_other_enemies_on_request(self) -> None:
        m = li.manifest(("drone",))
        self.assertEqual(sorted(n for n in m if n.startswith("enemies/")),
                         ["enemies/drone_side_0", "enemies/drone_side_1", "enemies/drone_top_0", "enemies/drone_top_1"])

    def test_every_enemy_asked_for_is_in_the_browser_game(self) -> None:
        source = (ROOT / "legacy/js/sprites.js").read_text(encoding="utf-8")
        for enemy in li.EARTH_ENEMIES:
            self.assertRegex(source, rf"\n    {enemy}: \{{ rows: ")


class Page(unittest.TestCase):
    def test_the_page_is_the_legacy_page_plus_two_scripts(self) -> None:
        original = (ROOT / "legacy/index.html").read_text(encoding="utf-8")
        page = li.page(original)
        self.assertLess(page.index("/__prelude.js"), page.index("js/nes.js"))
        self.assertGreater(page.index("/__export.js"), page.index("js/main.js"))
        self.assertEqual(page.replace('<script src="/__prelude.js"></script>\n', "").replace('<script src="/__export.js"></script>\n', ""), original)

    def test_a_changed_legacy_page_is_refused(self) -> None:
        with self.assertRaises(li.ImportError_):
            li.page("<html><body></body></html>")

    def test_legacy_is_untouched_in_git(self) -> None:
        changed = subprocess.run(["git", "status", "--porcelain", "--", "legacy"], cwd=ROOT, capture_output=True, text=True).stdout
        self.assertEqual(changed.strip(), "")

    def test_only_files_under_legacy_are_served(self) -> None:
        self.assertEqual(li.legacy_file("/js/nes.js"), (ROOT / "legacy/js/nes.js").resolve())
        for path in ("/../CLAUDE.md", "/js/../../project.godot", "/", "/js/none.js"):
            self.assertIsNone(li.legacy_file(path), path)

    def test_the_prelude_is_the_play_random_source_and_stops_the_loop(self) -> None:
        self.assertIn("seed << 13", li.PRELUDE)
        self.assertIn("seed >>> 17", li.PRELUDE)
        self.assertIn("seed << 5", li.PRELUDE)
        self.assertIn("requestAnimationFrame = () => 0", li.PRELUDE)

    def test_the_export_script_posts_what_the_manifest_names(self) -> None:
        script = li.EXPORT_JS.read_text(encoding="utf-8")
        for piece in ("'ships/chimera_'", "'_top_bank_l'", "'_top_bank_r'", "'_side'", "'enemies/'", "'font/legacy_font'", "'screenshot'", "__CONFIG__"):
            self.assertIn(piece, script)


class Font(unittest.TestCase):
    def test_the_characters_are_the_browser_games(self) -> None:
        chars = li.font_chars((ROOT / "legacy/js/nes.js").read_text(encoding="utf-8"))
        self.assertEqual(len(chars), 54)
        self.assertEqual(len(set(chars)), 54)
        self.assertTrue(chars.startswith("ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"))
        for c in ".,!?:-'/()+=><\"%[]":
            self.assertIn(c, chars)

    def test_the_layout_in_git_matches(self) -> None:
        layout = json.loads(li.FONT_LAYOUT.read_text(encoding="utf-8"))
        self.assertEqual(layout["image"], li.FONT_HOME, "the approved font")
        self.assertEqual(layout["chars"], li.font_chars((ROOT / "legacy/js/nes.js").read_text(encoding="utf-8")))
        self.assertEqual((layout["cell"], layout["columns"], layout["advance"]), ([8, 10], 16, 8))

    def test_a_sheet_of_the_wrong_size_is_refused(self) -> None:
        with self.assertRaises(li.ImportError_):
            li.font_layout("ABC", solid(10, 10, (255, 255, 255, 255)))


class Write(unittest.TestCase):
    def got(self, enemies: tuple[str, ...]) -> dict:
        files = {name: png(solid(4, 4, (200, 100, 50, 255))) for name in li.manifest(enemies)}
        files["font/legacy_font"] = png(solid(128, 10, (255, 255, 255, 255)))
        files["screenshot"] = png(solid(424, 240, (10, 20, 30, 255)))
        return {"files": files, "font": {"chars": "AB"}, "shot": {"ship": [212, 211], "tick": 420, "size": [424, 240]}}

    def test_pictures_are_brought_within_the_rules_and_registered(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            registry = t / "registry.json"
            kept = li.PREFIX + "ships/chimera_fighter_top.png"
            registry.write_text(json.dumps({"version": 1, "assets": {
                kept: {"status": "approved", "note": "his pick"}, "assets/audio/x.ogg": {"status": "approved"}}}), encoding="utf-8")
            paths = li.write(self.got(("fighter",)), ("fighter",), t / "assets", registry, t / "font.json", t / "out")
            self.assertEqual(len(paths), 18 + 4 + 1)
            reg = json.loads(registry.read_text(encoding="utf-8"))
            self.assertEqual(reg["assets"][kept], {"status": "approved", "note": "his pick"}, "an approval is never undone")
            self.assertEqual(reg["assets"][li.PREFIX + "enemies/fighter_top_0.png"]["status"], "placeholder")
            self.assertIn("assets/audio/x.ogg", reg["assets"])
            self.assertEqual(list(reg["assets"]), sorted(reg["assets"]))
            with Image.open(t / "assets/enemies/fighter_top_0.png") as im:
                self.assertEqual(im.getpixel((0, 0)), (197, 99, 49, 255), "snapped to 15-bit")
            self.assertEqual(json.loads((t / "out/screenshot.json").read_text(encoding="utf-8"))["ship"], [212, 211])
            self.assertTrue((t / "out/screenshot.png").is_file())
            self.assertEqual(json.loads((t / "font.json").read_text(encoding="utf-8"))["chars"], "AB")
            self.assertTrue((t / "assets/font/legacy_font.png").is_file())

    def test_an_approved_font_is_left_alone(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            registry = t / "registry.json"
            registry.write_text(json.dumps({"version": 1, "assets": {li.FONT_HOME: {"status": "approved", "note": "his"}}}), encoding="utf-8")
            paths = li.write(self.got(("fighter",)), ("fighter",), t / "assets", registry, t / "font.json", t / "out")
            self.assertEqual(len(paths), 18 + 4)
            self.assertFalse((t / "font.json").exists())
            self.assertFalse((t / "assets/font").exists())
            reg = json.loads(registry.read_text(encoding="utf-8"))["assets"]
            self.assertEqual(reg[li.FONT_HOME], {"status": "approved", "note": "his"})
            self.assertNotIn(li.PREFIX + "font/legacy_font.png", reg)

    def test_an_empty_or_partly_transparent_result_is_refused(self) -> None:
        with self.assertRaises(li.ImportError_):
            li.sprite("x", png(solid(4, 4, (0, 0, 0, 0))))
        half = solid(2, 2, (255, 255, 255, 255))
        half[0, 0, 3] = 127                        # under half: removed, and the rest stands
        self.assertEqual(li.sprite("x", png(half))[0, 0].tolist(), [0, 0, 0, 0])


if __name__ == "__main__":
    unittest.main()
