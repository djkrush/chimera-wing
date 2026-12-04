"""Builds a mixing page: every track of each song as its own sound, with a level and a mute, so the owner does
the mix (Claude cannot hear) and gives a verdict on each song.

  python tools/review/build_mix_page.py <description.json> [--name <name>]

The description:
  { "title": "...", "intro": "...",
    "choices": ["Candidate for the game", "Rework", "Scrap"],             optional; these are the default
    "songs": [ { "song": "data/audio/songs/take_b.json", "heading": "...", "text": "..." } ] }

Output: tools/out/pages/<name>/index.html and, beside it, one file a song, stems/<song id>.mp3: its tracks one
after another (mono, 32 kHz: a mixing page needs all the tracks in memory at once), with each track's place in
the file written into the page. Publish the folder's files together (files.json lists them); the page loads a
song's file only when the song is opened. The stems add up to the song exactly (render.render_stems); the page
places each at its track's pan. What comes back is a line a song: its verdict, notes and "mix: name=percent",
which goes into the idea as `mix={"<style>": {"name": percent / 100}}` (tools/audio/styles.py).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
import engine
import render

TEMPLATE = Path(__file__).resolve().parent / "mix.html"
OUT = ROOT / "tools/out/pages"
RATE = 32000
BITRATE = "56k"
CHOICES = ["Candidate for the game", "Rework", "Scrap"]
GROUPS = (("Drums", lambda tr: tr["inst"] in render.KITS), ("Bass", lambda tr: tr["inst"].startswith(("sub_", "bass_"))), ("Everything else", lambda tr: True))


class MixError(Exception):
    pass


def mp3_of(x: np.ndarray) -> bytes:
    mono = x.mean(axis=0)
    return subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(engine.SR), "-ac", "1", "-i", "-", "-ar", str(RATE),
                           "-c:a", "libmp3lame", "-b:a", BITRATE, "-map_metadata", "-1", "-f", "mp3", "-"],
                          input=mono.astype("<f4").tobytes(), check=True, capture_output=True).stdout


def marks(song: dict) -> list[list]:
    """[seconds, "bar N"] every 8 bars, for the page to say where the player is."""
    bar = 16 * render.step_of(song)
    return [[round(i * bar, 2), f"bar {i + 1}"] for i in range(0, render.song_steps(song) // 16, 8)]


def group_of(track: dict) -> str:
    return next(label for label, test in GROUPS if test(track))


def build(description: dict, name: str, out: Path = OUT) -> Path:
    for key in ("title", "intro", "songs"):
        if not description.get(key):
            raise MixError(f"the description has no '{key}'")
    folder = out / name
    songs = []
    for entry in description["songs"]:
        try:
            song = render.load_song(ROOT / entry["song"])
            names, stems = render.render_stems(song)
        except (ValueError, OSError, KeyError) as e:
            raise MixError(f"{entry.get('song')}: {e}") from e
        order = sorted(range(len(names)), key=lambda i: [g for g, _ in GROUPS].index(group_of(song["tracks"][i])))
        tracks, packed = [], b""
        for i in order:
            tr = song["tracks"][i]
            sound = mp3_of(stems[i])
            tracks.append({"name": names[i], "inst": tr["inst"], "at": len(packed), "size": len(sound), "pan": tr.get("pan", 0.0), "group": group_of(tr)})
            packed += sound
        file = f"stems/{song['id']}.mp3"
        (folder / "stems").mkdir(parents=True, exist_ok=True)
        (folder / file).write_bytes(packed)
        songs.append({"id": song["id"], "file": file, "heading": entry.get("heading") or song.get("title") or song["id"], "text": entry.get("text", ""),
                      "seconds": round(render.song_steps(song) * render.step_of(song), 4), "marks": marks(song), "tracks": tracks})
        print(f"{song['id']}: {len(tracks)} tracks")
    data = {"name": name, "title": description["title"], "intro": description["intro"], "rate": RATE,
            "choices": description.get("choices") or CHOICES, "songs": songs}
    html = TEMPLATE.read_text(encoding="utf-8").replace("__TITLE__", description["title"].replace("<", "&lt;"))
    html = html.replace("__DATA__", json.dumps(data).replace("</", "<\\/"))
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "index.html").write_bytes(html.encode("utf-8"))
    (folder / "files.json").write_bytes(json.dumps([{"as": f.relative_to(folder).as_posix(), "path": str(f)}
                                                    for f in sorted(folder.rglob("*")) if f.is_file() and f.name != "files.json"], indent=1).encode("utf-8"))
    return folder / "index.html"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build a mixing page.")
    ap.add_argument("description", type=Path)
    ap.add_argument("--name")
    a = ap.parse_args(argv)
    try:
        page = build(json.loads(a.description.read_text(encoding="utf-8")), a.name or a.description.stem)
    except (MixError, OSError, json.JSONDecodeError, subprocess.CalledProcessError) as e:
        print(f"Cannot build the mixing page: {e}")
        return 1
    files = [f for f in page.parent.rglob("*") if f.is_file()]
    print(f"{page} ({len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.0f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
