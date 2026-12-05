"""A kept answer is worked out once, and again when a file it depends on changes (test/tools/kept.py)."""
import tempfile
import unittest
from pathlib import Path

import kept


class Kept(unittest.TestCase):
    def test_it_is_worked_out_once_and_again_when_a_file_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "song.json"
            source.write_text("one", encoding="utf-8")
            calls = []

            def work() -> list[int]:
                calls.append(1)
                return [len(calls)]
            self.assertEqual(kept.answer("x", [source], work, Path(tmp) / "kept"), [1])
            self.assertEqual(kept.answer("x", [source], work, Path(tmp) / "kept"), [1], "not worked out again")
            source.write_text("two", encoding="utf-8")
            self.assertEqual(kept.answer("x", [source], work, Path(tmp) / "kept"), [2], "the file changed")
            self.assertEqual(len(list((Path(tmp) / "kept").glob("x_*.json"))), 1, "the old answer is thrown away")

    def test_the_sound_tool_is_its_code_and_its_samples(self) -> None:
        names = [p.name for p in kept.sound_tool()]
        self.assertIn("render.py", names)
        self.assertNotIn("__pycache__", " ".join(str(p) for p in kept.sound_tool()))


if __name__ == "__main__":
    unittest.main()
