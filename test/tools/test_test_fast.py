"""The test command's pure parts: which folders a change calls for, and how a GUT log is read."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import test_fast


class ChangedFolders(unittest.TestCase):
    def test_the_design_mapping(self) -> None:
        self.assertEqual(test_fast.folders_for(["scripts/sim/ship.gd"]), ["test/unit", "test/integration", "test/replays"])
        self.assertEqual(test_fast.folders_for(["scripts/view/hud.gd", "scenes/main.tscn"]), ["test/integration"])
        self.assertEqual(test_fast.folders_for(["tools/build_stamp.py"]), ["test/tools"])
        self.assertIn("test/unit", test_fast.folders_for(["data/ship/hulls.json"]))

    def test_words_call_for_nothing_and_unknown_files_for_everything(self) -> None:
        self.assertEqual(test_fast.folders_for(["docs/roadmap.md", "CHANGELOG.md", "legacy/js/game.js"]), [])
        self.assertEqual(test_fast.folders_for(["project.godot"]), list(test_fast.EVERYTHING))

    def test_the_bots_never_run_from_changed(self) -> None:
        self.assertNotIn("test/bots", test_fast.folders_for(["test/bots/test_bot.gd", "scripts/bot/policy.gd"]))


class GutLog(unittest.TestCase):
    def test_summary_is_read(self) -> None:
        log = ("= Run Summary\nres://test/unit/test_a.gd\n- test_x\n    [Failed]:  expected 1\n"
               "Scripts           2\nTests             5\nPassing Tests     4\nFailing Tests     1\n")
        total, failed, lines = test_fast.gut_summary(log)
        self.assertEqual((total, failed), (5, 1))
        self.assertEqual(lines[0], "res://test/unit/test_a.gd - test_x")

    def test_a_log_with_no_summary_counts_no_tests(self) -> None:
        self.assertEqual(test_fast.gut_summary("SCRIPT ERROR: Parse Error")[:2], (0, 0))

    def test_result_line(self) -> None:
        line = test_fast.result_line("PASS", 12.4, 9, 0, {"tests": 20, "ok": True})
        self.assertEqual(line, "RESULT: PASS in 12 s (9 GUT tests, 0 failing; Python 20 tests OK)")


if __name__ == "__main__":
    unittest.main()
