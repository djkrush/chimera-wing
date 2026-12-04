"""Where Blender is, for the art tools. Blender is not on PATH on the owner's PC.

  python tools/art/blender_find.py        prints the program found

Searched in order: the CHIMERA_BLENDER environment variable; `blender` on PATH; the newest
%LOCALAPPDATA%\\Programs\\blender-*; the newest Program Files\\Blender Foundation\\Blender *.
"""
import os
import re
import shutil
import sys
from pathlib import Path

PROGRAM = "blender.exe" if os.name == "nt" else "blender"


class BlenderNotFound(FileNotFoundError):
    pass


def version_key(folder: Path) -> tuple[int, ...]:
    """The numbers in a folder's name, so 5.10 sorts after 5.2."""
    return tuple(int(n) for n in re.findall(r"\d+", folder.name))


def newest(parent: Path, pattern: str) -> Path | None:
    """The program in the highest-numbered folder matching `pattern` under `parent` that holds one."""
    if not parent.is_dir():
        return None
    for folder in sorted((f for f in parent.glob(pattern) if f.is_dir()), key=version_key, reverse=True):
        if (folder / PROGRAM).is_file():
            return folder / PROGRAM
    return None


def find(env: dict[str, str] | None = None, which=shutil.which) -> str:
    env = os.environ if env is None else env
    override = env.get("CHIMERA_BLENDER")
    if override:
        if Path(override).is_file():
            return override
        raise BlenderNotFound(f"CHIMERA_BLENDER names {override}, which is not a file")
    on_path = which("blender")
    if on_path:
        return on_path
    places = []
    if env.get("LOCALAPPDATA"):
        places.append((Path(env["LOCALAPPDATA"]) / "Programs", "blender-*"))
    for key in ("ProgramFiles", "ProgramW6432"):
        if env.get(key):
            places.append((Path(env[key]) / "Blender Foundation", "Blender*"))
    for parent, pattern in places:
        found = newest(parent, pattern)
        if found:
            return str(found)
    raise BlenderNotFound("Blender not found: install it, or set CHIMERA_BLENDER to its program")


if __name__ == "__main__":
    try:
        print(find())
    except BlenderNotFound as e:
        sys.exit(str(e))
