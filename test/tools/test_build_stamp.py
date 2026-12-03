"""The build stamp: its fields, and a data hash that changes with the data and ignores the stamp itself."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build_stamp


class BuildStamp(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "data/play").mkdir(parents=True)
        (self.root / "data/play/journal_version.json").write_text('{ "version": 7 }', encoding="utf-8")

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_fields(self) -> None:
        s = build_stamp.stamp(self.root)
        self.assertEqual(set(s), {"commit", "dirty", "date", "branch", "journal_version", "data_hash"})
        self.assertEqual(s["journal_version"], 7)

    def test_the_hash_follows_the_data_and_not_the_stamp(self) -> None:
        before = build_stamp.data_hash(self.root)
        written = build_stamp.write(self.root)
        self.assertEqual(json.loads((self.root / build_stamp.STAMP).read_text(encoding="utf-8")), written)
        self.assertEqual(build_stamp.data_hash(self.root), before)
        (self.root / "data/extra.json").write_text("{}", encoding="utf-8")
        self.assertNotEqual(build_stamp.data_hash(self.root), before)

    def test_line_ends_do_not_change_the_hash(self) -> None:
        f = self.root / "data/a.json"
        f.write_bytes(b"{\n}\n")
        lf = build_stamp.data_hash(self.root)
        f.write_bytes(b"{\r\n}\r\n")
        self.assertEqual(build_stamp.data_hash(self.root), lf)

    def test_the_real_journal_version_is_one_number(self) -> None:
        self.assertIsInstance(json.loads((ROOT / "data/play/journal_version.json").read_text(encoding="utf-8"))["version"], int)


if __name__ == "__main__":
    unittest.main()
