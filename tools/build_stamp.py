"""Writes data/play/build.json, the build stamp: commit, date, branch, journal version, and a hash of every
file under data/ except the stamp itself. The game and the journal read it; builds from develop keep the
journal on and builds from main turn it off (docs/process.md).

  python tools/build_stamp.py           write the stamp and print it
  python tools/build_stamp.py --print   print what it would write, and write nothing
"""
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NOTES = "Playtest Notes.md"
STAMP = "data/play/build.json"


def git(root: Path, *args: str) -> str:
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def data_hash(root: Path) -> str:
    """One hash over every file under data/ but the stamp: path and bytes, in path order, line ends as LF."""
    h = hashlib.sha256()
    for p in sorted((root / "data").rglob("*")):
        rel = p.relative_to(root).as_posix()
        if p.is_file() and rel != STAMP:
            h.update(rel.encode("utf-8") + b"\0" + p.read_bytes().replace(b"\r\n", b"\n") + b"\0")
    return h.hexdigest()[:16]


def dirty(porcelain: str) -> bool:
    """True when `git status --porcelain` lists a change to anything but the owner's notes file, which is not
    part of the game and which every build adds a heading to."""
    return any(line.strip() and line.strip().split(maxsplit=1)[-1].strip('"') != NOTES for line in porcelain.splitlines())


def stamp(root: Path = ROOT, now: datetime.datetime | None = None) -> dict:
    version = json.loads((root / "data/play/journal_version.json").read_text(encoding="utf-8"))["version"]
    return {
        "commit": git(root, "rev-parse", "--short", "HEAD") or "unknown",
        "dirty": dirty(git(root, "status", "--porcelain")),
        "date": (now or datetime.datetime.now()).strftime("%Y-%m-%d %H:%M"),
        "branch": git(root, "rev-parse", "--abbrev-ref", "HEAD") or "unknown",
        "journal_version": int(version),
        "data_hash": data_hash(root),
    }


def write(root: Path = ROOT) -> dict:
    s = stamp(root)
    (root / STAMP).write_bytes((json.dumps(s, indent="\t") + "\n").encode("utf-8"))
    return s


if __name__ == "__main__":
    print(json.dumps(stamp() if "--print" in sys.argv else write(), indent=1))
