"""A slow answer kept between test runs for as long as everything it was worked out from is unchanged.

  kept.answer("song_peak", [song_file] + kept.sound_tool(), lambda: slow())

The answer (anything JSON holds) is stored in tools/out/test_kept/ (not in git) under a hash of the bytes of
every file named, so a changed song, tool or sample is always worked out again, and a fresh checkout works
everything out once. Delete the folder to work everything out again.
"""
import hashlib
import json
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[2]
FOLDER = ROOT / "tools/out/test_kept"


def sound_tool() -> list[Path]:
    """Every file a rendered song depends on besides its own: the sound tool's code and its samples."""
    return sorted(p for p in (ROOT / "tools/audio").rglob("*") if p.is_file() and "__pycache__" not in p.parts)


def key(files: list[Path]) -> str:
    h = hashlib.sha256()
    for path in files:
        h.update(path.as_posix().encode("utf-8"))
        h.update(hashlib.sha256(path.read_bytes()).digest())
    return h.hexdigest()


def answer(name: str, files: list[Path], work: Callable[[], Any], folder: Path = FOLDER) -> Any:
    """What `work` gives, worked out only when a file in `files` differs from the last time."""
    at = folder / f"{name}_{key(files)[:24]}.json"
    if at.is_file():
        return json.loads(at.read_text(encoding="utf-8"))["answer"]
    out = work()
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob(f"{name}_*.json"):
        old.unlink()
    at.write_text(json.dumps({"answer": out}), encoding="utf-8")
    return out
