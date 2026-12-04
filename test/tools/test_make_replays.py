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

    def test_every_listed_recording_is_stored_with_its_event_list(self) -> None:
        for stage, seeds in mr.REPLAYS.items():
            self.assertTrue((ROOT / f"data/stages/{stage}.json").is_file(), stage)
            for seed in seeds:
                for ext in (".rec", ".events"):
                    self.assertTrue((mr.STORE / (mr.name(stage, seed) + ext)).is_file(), mr.name(stage, seed) + ext)
        stored = {p.name for p in mr.STORE.iterdir() if p.suffix in (".rec", ".events")}
        listed = {mr.name(s, n) + e for s, seeds in mr.REPLAYS.items() for n in seeds for e in (".rec", ".events")}
        self.assertEqual(stored, listed, "no stored recording the command would not re-make")

    def test_a_changed_or_missing_file_is_named(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fresh, stored = Path(tmp) / "fresh", Path(tmp) / "stored"
            fresh.mkdir()
            stored.mkdir()
            for stage, seeds in mr.REPLAYS.items():
                for seed in seeds:
                    for ext in (".rec", ".events"):
                        (fresh / (mr.name(stage, seed) + ext)).write_text("a\n", encoding="utf-8")
                        (stored / (mr.name(stage, seed) + ext)).write_text("a\n", encoding="utf-8")
            self.assertEqual(mr.differing(fresh, stored), [])
            (stored / "fixture_min_seed1.events").write_text("b\n", encoding="utf-8")
            (stored / "fixture_min_seed3.rec").unlink()
            self.assertEqual(mr.differing(fresh, stored), ["fixture_min_seed1.events", "fixture_min_seed3.rec"])


if __name__ == "__main__":
    unittest.main()
