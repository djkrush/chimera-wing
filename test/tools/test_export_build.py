"""The build tool's note heading: every new build gets its heading in the owner's notes file. The export itself
needs Godot and is proved by running it (`python tools/export_build.py --check`)."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build_stamp
import export_build as eb

STAMP = {"commit": "324a36a", "dirty": False, "date": "2026-12-04 06:10"}
FILE = "# Playtest notes\n\nHow to.\n\n## Notes\n\n### Build A05068D, 2026-12-04 05:41\n\nThe ship is too fast.\n"


class NotesHeading(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.notes = self.root / eb.NOTES

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_the_heading_is_the_line_the_game_shows_under_pause(self) -> None:
        self.assertEqual(eb.notes_heading(STAMP), "### Build 324A36A, 2026-12-04 06:10")
        self.assertEqual(eb.notes_heading({**STAMP, "dirty": True}), "### Build 324A36A+, 2026-12-04 06:10")

    def test_a_new_build_goes_first_under_notes_and_his_words_are_untouched(self) -> None:
        self.notes.write_text(FILE, encoding="utf-8", newline="\n")
        self.assertTrue(eb.add_notes_heading(self.root, STAMP))
        self.assertEqual(self.notes.read_text(encoding="utf-8"), FILE.replace(
            "## Notes\n\n", "## Notes\n\n### Build 324A36A, 2026-12-04 06:10\n\n"))

    def test_building_the_same_commit_again_adds_nothing(self) -> None:
        self.notes.write_text(FILE, encoding="utf-8", newline="\n")
        eb.add_notes_heading(self.root, STAMP)
        once = self.notes.read_text(encoding="utf-8")
        self.assertFalse(eb.add_notes_heading(self.root, {**STAMP, "date": "2026-12-04 07:00"}))
        self.assertEqual(self.notes.read_text(encoding="utf-8"), once)
        self.assertTrue(eb.add_notes_heading(self.root, {**STAMP, "dirty": True}), "the same commit with changes is another build")

    def test_a_missing_file_or_section_is_left_alone(self) -> None:
        self.assertFalse(eb.add_notes_heading(self.root, STAMP))
        self.notes.write_text("# Playtest notes\n", encoding="utf-8")
        self.assertFalse(eb.add_notes_heading(self.root, STAMP))
        self.assertEqual(self.notes.read_text(encoding="utf-8"), "# Playtest notes\n")

    def test_the_real_notes_file_has_the_section_headings_go_under(self) -> None:
        self.assertIn(eb.NOTES_UNDER, (ROOT / eb.NOTES).read_text(encoding="utf-8").split("\n"))

    def test_the_notes_file_never_makes_a_build_dirty(self) -> None:
        self.assertFalse(build_stamp.dirty(""))
        self.assertFalse(build_stamp.dirty(' M "Playtest Notes.md"'))
        self.assertFalse(build_stamp.dirty('M  "Playtest Notes.md"' + chr(10)))
        self.assertTrue(build_stamp.dirty(' M "Playtest Notes.md"' + chr(10) + ' M scripts/run/main.gd'))
        self.assertTrue(build_stamp.dirty("?? new_file.gd"))


if __name__ == "__main__":
    unittest.main()
