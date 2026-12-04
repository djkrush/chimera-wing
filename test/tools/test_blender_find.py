"""Where the art tools look for Blender, in order, with made-up folders."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import blender_find as bf
import blender_chimera_test as take


def install(folder: Path) -> Path:
    folder.mkdir(parents=True)
    (folder / bf.PROGRAM).write_bytes(b"")
    return folder / bf.PROGRAM


class Find(unittest.TestCase):
    def test_the_override_wins_and_must_exist(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            program = install(Path(tmp) / "mine")
            self.assertEqual(bf.find({"CHIMERA_BLENDER": str(program)}, which=lambda n: "on-path"), str(program))
            with self.assertRaises(bf.BlenderNotFound):
                bf.find({"CHIMERA_BLENDER": str(Path(tmp) / "none.exe")}, which=lambda n: "on-path")

    def test_path_comes_before_the_folders(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            install(Path(tmp) / "Programs/blender-5.2.2-windows-x64")
            self.assertEqual(bf.find({"LOCALAPPDATA": tmp}, which=lambda n: "on-path"), "on-path")

    def test_the_newest_version_in_local_programs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            install(Path(tmp) / "Programs/blender-5.2.2-windows-x64")
            newest = install(Path(tmp) / "Programs/blender-5.10.0-windows-x64")
            (Path(tmp) / "Programs/blender-9.0-empty").mkdir()            # a folder with no program is passed over
            (Path(tmp) / "Programs/blender-dl").mkdir()
            self.assertEqual(bf.find({"LOCALAPPDATA": tmp}, which=lambda n: None), str(newest))

    def test_program_files_is_last(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            program = install(Path(tmp) / "pf/Blender Foundation/Blender 5.2")
            self.assertEqual(bf.find({"LOCALAPPDATA": tmp, "ProgramFiles": str(Path(tmp) / "pf")}, which=lambda n: None), str(program))

    def test_nothing_found_says_what_to_do(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(bf.BlenderNotFound, "CHIMERA_BLENDER"):
                bf.find({"LOCALAPPDATA": tmp}, which=lambda n: None)


class Take(unittest.TestCase):
    def test_blender_is_run_with_no_window_on_the_tools_own_file(self) -> None:
        cmd = take.command("blender", Path("out.png"), 248)
        self.assertEqual(cmd[:4], ["blender", "--background", "--factory-startup", "--python"])
        self.assertTrue(cmd[4].endswith("blender_chimera_test.py"))
        self.assertEqual(cmd[5:], ["--", "out.png", "248"])

    def test_the_render_is_a_whole_multiple_of_the_sprite(self) -> None:
        self.assertEqual((take.SPRITE, take.OVERSIZE, take.RAMPS), (31, 8, 4))
        self.assertEqual(take.linear("#000000")[:3], (0.0, 0.0, 0.0))
        self.assertAlmostEqual(take.linear("#ffffff")[0], 1.0)


if __name__ == "__main__":
    unittest.main()
