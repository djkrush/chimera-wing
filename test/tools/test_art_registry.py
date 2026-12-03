"""The art registry tool lists assets and reports their status, and the registry in git is sound."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import registry

SAMPLE = {"version": 1, "assets": {
    "assets/ship/chimera_fighter.png": {"status": "approved"},
    "assets/audio/shot.ogg": {"status": "placeholder", "note": "stand-in"},
    "assets/enemies/fighter.png": {"status": "placeholder"}}}


class Registry(unittest.TestCase):
    def test_listing_is_in_path_order_and_filters(self) -> None:
        self.assertEqual([p for p, _ in registry.listing(SAMPLE)],
                         ["assets/audio/shot.ogg", "assets/enemies/fighter.png", "assets/ship/chimera_fighter.png"])
        self.assertEqual(registry.listing(SAMPLE, "approved"), [("assets/ship/chimera_fighter.png", "approved")])

    def test_counts(self) -> None:
        self.assertEqual(registry.counts(SAMPLE), {"placeholder": 2, "approved": 1})

    def test_problems_are_named(self) -> None:
        self.assertEqual(registry.problems(SAMPLE), [])
        bad = {"version": 2, "assets": {"a\\b.png": {"status": "done"}}}
        self.assertEqual(len(registry.problems(bad)), 3)

    def test_the_command_prints_the_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "registry.json"
            f.write_text(json.dumps(SAMPLE), encoding="utf-8")
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = registry.main(["--file", str(f)])
            self.assertEqual(code, 0)
            self.assertIn("3 assets: 1 approved, 2 placeholder", out.getvalue())

    def test_the_real_registry_is_sound(self) -> None:
        self.assertEqual(registry.problems(registry.load()), [])


if __name__ == "__main__":
    unittest.main()
