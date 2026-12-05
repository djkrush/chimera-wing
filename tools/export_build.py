"""Makes the Windows build the owner plays: writes the build stamp, exports the "Windows" preset to
export/windows/, and copies it to play/build/ ("Test Chimera Wing.cmd" runs it from there).

  python tools/export_build.py           build
  python tools/export_build.py --check   build, then start the build for two seconds to prove that it starts

Each new build also gets its heading in "Playtest Notes.md" (newest first, under "## Notes"), so the owner
writes under it and never types a build number. The heading carries what the game shows under PAUSE.

Stops with a plain message if the export templates are missing or the game is running (Windows locks a
running program's file, so the copy would fail half way).
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_stamp
import godot_path

ROOT = Path(__file__).resolve().parents[1]
EXE = "ChimeraWing.exe"
OUT = ROOT / "export/windows"
PLAY = ROOT / "play/build"
NOTES = build_stamp.NOTES
NOTES_UNDER = "## Notes"


def templates_dir() -> Path:
    appdata = os.environ.get("APPDATA", str(Path.home() / "AppData/Roaming"))
    return Path(appdata) / "Godot/export_templates" / godot_path.version()


def game_running() -> bool:
    if os.name != "nt":
        return False
    out = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {EXE}", "/FO", "CSV", "/NH"],
                         capture_output=True, text=True).stdout
    return EXE.lower() in out.lower()


def notes_heading(stamp: dict) -> str:
    """A build's heading in the notes file: the build line the game shows under PAUSE."""
    return f"### Build {str(stamp['commit']).upper()}{'+' if stamp.get('dirty') else ''}, {stamp['date']}"


def add_notes_heading(root: Path, stamp: dict) -> bool:
    """Puts the build's heading first under "## Notes" in the notes file. Nothing is written when the file or
    that section is missing, or when this commit's build already has a heading; returns whether it wrote."""
    path = root / NOTES
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    heading = notes_heading(stamp)
    lines = text.split("\n")
    if NOTES_UNDER not in lines or any(line.startswith(heading.rsplit(",", 1)[0] + ",") for line in lines):
        return False
    at = lines.index(NOTES_UNDER) + 1
    lines[at:at] = ["", heading] if at < len(lines) and lines[at] == "" else ["", heading, ""]
    path.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return True


def main() -> int:
    template = templates_dir() / "windows_release_x86_64.exe"
    if not template.exists():
        print(f"The Windows export templates for Godot {godot_path.version()} are missing ({template}).\n"
              "Install them from the Godot editor: Editor > Manage Export Templates > Download and Install.")
        return 2
    if game_running():
        print(f"{EXE} is running. Close the game, then run this again.")
        return 2
    OUT.mkdir(parents=True, exist_ok=True)
    stamp = build_stamp.write(ROOT)
    target = OUT / EXE
    target.unlink(missing_ok=True)
    r = subprocess.run([godot_path.find(), "--headless", "--path", str(ROOT), "--export-release", "Windows"],
                       cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if not target.exists():
        print("The export made no program. Godot said:\n" + (r.stdout + r.stderr)[-3000:])
        return 1
    PLAY.mkdir(parents=True, exist_ok=True)
    for f in OUT.iterdir():
        if f.is_file() and f.name != ".gdignore":
            shutil.copy2(f, PLAY / f.name)
    print(f"Built {target.relative_to(ROOT).as_posix()} ({target.stat().st_size // 1024} KB) from "
          f"{stamp['branch']} {stamp['commit']}{' (uncommitted changes)' if stamp['dirty'] else ''}; "
          f"copied to {PLAY.relative_to(ROOT).as_posix()}/")
    if add_notes_heading(ROOT, stamp):
        print(f'Added "{notes_heading(stamp)}" to {NOTES}')
    if "--check" in sys.argv:
        try:
            code = subprocess.run([str(PLAY / EXE), "--quit-after", "120"], timeout=60).returncode
        except subprocess.TimeoutExpired:
            print("CHECK: the build started but did not quit within 60 s")
            return 1
        print("CHECK: the build started and quit cleanly" if code == 0 else f"CHECK: the build ended with code {code}")
        return 0 if code == 0 else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
