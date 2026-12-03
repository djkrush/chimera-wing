"""README.md is the owner's map: every tool under tools/ and every .cmd in the repository is named in it,
and CLAUDE.md stays under 200 lines."""
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {"out", "__pycache__", "arrangements"}   # arrangements are songs, not tools; the folder is named
TOOL_SUFFIXES = {".py", ".sh", ".cmd", ".gd"}


def tools() -> list[str]:
    """Every tool file under tools/, from the repository root (templates and output are not tools)."""
    return sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "tools").rglob("*")
                  if p.is_file() and p.suffix in TOOL_SUFFIXES and not SKIP_DIRS & set(p.relative_to(ROOT).parts))


def cmd_files() -> list[str]:
    """Every .cmd in git or waiting to be added, outside legacy/ and the add-ons."""
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "*.cmd"], cwd=ROOT,
                         capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
    return sorted(f for f in out if not f.startswith(("legacy/", "addons/")))


class Readme(unittest.TestCase):
    def setUp(self) -> None:
        self.readme = (ROOT / "README.md").read_text(encoding="utf-8")

    def test_every_tool_is_named(self) -> None:
        missing = [t for t in tools() if t not in self.readme and t.replace("/", "\\") not in self.readme]
        self.assertEqual(missing, [], "tools not named in README.md")

    def test_the_arrangements_folder_is_named(self) -> None:
        self.assertIn("tools/audio/arrangements", self.readme.replace("\\", "/"))

    def test_every_cmd_is_named(self) -> None:
        found = cmd_files()
        self.assertIn("play.cmd", found)
        missing = [c for c in found if c not in self.readme and c.replace("/", "\\") not in self.readme]
        self.assertEqual(missing, [], ".cmd files not named in README.md")

    def test_claude_md_is_short_and_opens_with_the_first_tenet(self) -> None:
        lines = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").splitlines()
        self.assertLess(len(lines), 200, "CLAUDE.md is under 200 lines")
        self.assertIn("## The first tenet", "\n".join(lines[:5]))
        self.assertIn("**You, Claude, are responsible for the development, maintenance, and upkeep of this project.**", "\n".join(lines[:6]))

    def test_claude_md_names_every_command(self) -> None:
        claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8")
        for command in ("tools/test_fast.py --changed", "tools/test.sh", "tools/godot.sh", "tools/export_build.py",
                        "tools/build_stamp.py", "tools/review/build_page.py", "tools/art/registry.py", "play.cmd",
                        "Play Chimera Wing.cmd"):
            self.assertIn(command, claude, command)


if __name__ == "__main__":
    unittest.main()
