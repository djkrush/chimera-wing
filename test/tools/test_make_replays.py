"""The command that re-makes the stored recordings: what it runs, and how it tells a change. Godot is not run
here; test/replays/test_replays.gd replays what is stored."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import make_replays as mr


class MakeReplays(unittest.TestCase):
    def test_the_bot_is_run_with_no_window_on_one_stage_and_seed(self) -> None:
        cmd = mr.command("godot", "fixture_min", 2, Path("out"))
        self.assertEqual(cmd[:6], ["godot", "--headless", "--path", str(ROOT), "-s", "tools/bot_run.gd"])
        self.assertEqual(cmd[6:], ["--", "--stage", "fixture_min", "--seed", "2", "--out", "out", "--name", "fixture_min_seed2"])

    def test_guns_other_than_the_first_are_passed_on_and_named_in_the_file(self) -> None:
        cmd = mr.command("godot", "fixture_ship", 1, Path("out"), "vulcan,helix,shotgun")
        self.assertEqual(cmd[-4:], ["--name", "fixture_ship_seed1_vulcan_helix_shotgun", "--guns", "vulcan,helix,shotgun"])

    def test_every_listed_recording_is_stored_with_its_event_list(self) -> None:
        for stage, seed, guns in mr.REPLAYS:
            self.assertTrue((ROOT / f"data/stages/{stage}.json").is_file(), stage)
            for ext in (".rec", ".events"):
                self.assertTrue((mr.STORE / (mr.name(stage, seed, guns) + ext)).is_file(), mr.name(stage, seed, guns) + ext)
        stored = {p.name for p in mr.STORE.iterdir() if p.suffix in (".rec", ".events")}
        listed = {mr.name(s, n, g) + e for s, n, g in mr.REPLAYS for e in (".rec", ".events")}
        self.assertEqual(stored, listed, "no stored recording the command would not re-make")

    def test_a_changed_or_missing_file_is_named(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fresh, stored = Path(tmp) / "fresh", Path(tmp) / "stored"
            fresh.mkdir()
            stored.mkdir()
            for stage, seed, guns in mr.REPLAYS:
                for ext in (".rec", ".events"):
                    (fresh / (mr.name(stage, seed, guns) + ext)).write_text("a\n", encoding="utf-8")
                    (stored / (mr.name(stage, seed, guns) + ext)).write_text("a\n", encoding="utf-8")
            self.assertEqual(mr.differing(fresh, stored), [])
            (stored / "fixture_min_seed1.events").write_text("b\n", encoding="utf-8")
            (stored / "fixture_min_seed3.rec").unlink()
            self.assertEqual(mr.differing(fresh, stored), ["fixture_min_seed1.events", "fixture_min_seed3.rec"])


if __name__ == "__main__":
    unittest.main()
