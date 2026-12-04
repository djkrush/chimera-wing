"""Builds an approval page of sounds: renders each take with the sound tool, then hands an ordinary page
description to build_page.py.

  python tools/review/build_audio_page.py <description.json> [--name <name>]

The description is build_page.py's, except that a card may have "takes" in place of "audio":
  "takes": [ { "sfx": "shoot", "caption": "..." },                     an effect from data/audio/sfx.json
             { "sfx": "beam", "variant": 2 },                          one variant of a random-pitch effect
             { "sfx": "vulcan", "burst": 12 },                         a gun's sound as the game plays it: 12 times,
                                                                       0.1 s apart ("gap" seconds changes that)
             { "song": "data/audio/songs/x.json" },                    a song: one seamless loop
             { "song": "...", "once": true },                          ... or a single pass from silence, with its tail
             { "song": "...", "repeat": 2 },                           ... or the loop played through twice
             { "song": "legacy:mission", "seconds": 60 },              one of the browser game's songs, cut and faded
             { "legacy": "sfx/shoot.wav" },                            the browser game's own sound, as captured by
                                                                       tools/audio/legacy_capture.py
             { "song_data": { a whole song }, "normalize": 0.7 } ]     a song written into the description itself
                                                                       (instrument auditions); normalize sets its peak
Song paths are from the repository root. Cards without takes pass through unchanged.

Output: tools/out/pages/<name>/index.html, with the rendered sounds and the description it was built from in
tools/out/pages/<name>/media/. The plan is docs/designs/phase-b.md (section 4.4).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_page
import engine
import legacy_capture
import render

MP3_QUALITY = 3   # LAME's scale: about 175 kbit/s
BURST_GAP = 0.1   # seconds: the game plays a gun's sound at most once every 6 ticks (SoundPlayer.GUN_GAP)
LONG = 4.0        # seconds: anything longer goes on the page as MP3, shorter as WAV


def write_mp3(x: np.ndarray, path: Path) -> None:
    """MP3 for a page: every browser plays it (Safari does not play Ogg). The game's own files are never MP3."""
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(engine.SR), "-ac", "2", "-i", "-",
                    "-map_metadata", "-1", "-c:a", "libmp3lame", "-q:a", str(MP3_QUALITY), str(path)],
                   input=render.pcm16(x).tobytes(), check=True)


def cut(x: np.ndarray, seconds: float, fade: float = 2.0) -> np.ndarray:
    """The first `seconds`, faded out over the last `fade`."""
    n = int(seconds * engine.SR)
    if x.shape[1] <= n:
        return x
    out = x[:, :n].copy()
    f = min(n, int(fade * engine.SR))
    out[:, n - f:] *= np.linspace(1, 0, f)
    return out


def take_sound(take: dict, sfx_doc: dict | None, legacy_dir: Path) -> np.ndarray:
    """The samples of one take."""
    if "sfx" in take:
        if sfx_doc is None or take["sfx"] not in sfx_doc["sfx"]:
            raise build_page.PageError(f"no effect named {take['sfx']} in data/audio/sfx.json")
        x = render.render_sfx(sfx_doc, take["sfx"], int(take.get("variant", 1)) - 1)
        if take.get("burst"):       # a gun's sound as the game plays it: again and again, a fixed gap apart
            gap = int(float(take.get("gap", BURST_GAP)) * engine.SR)
            count = int(take["burst"])
            out = np.zeros((2, gap * (count - 1) + x.shape[1]))
            for i in range(count):
                out[:, i * gap:i * gap + x.shape[1]] += x
            x = out
    elif "song_data" in take:
        bad = render.song_problems(take["song_data"])
        if bad:
            raise build_page.PageError(f"{take['song_data'].get('id')}: " + "; ".join(bad))
        x = render.render_song(take["song_data"], once=bool(take.get("once")))
    elif "song" in take:
        ref = take["song"]
        if ref.startswith("legacy:"):
            library = legacy_capture.legacy_songs()
            if ref[7:] not in library:
                raise build_page.PageError(f"the browser game has no song named {ref[7:]}")
            song = library[ref[7:]]
        else:
            try:
                song = render.load_song(ROOT / ref)
            except (OSError, ValueError) as e:
                raise build_page.PageError(str(e)) from e
        x = render.render_song(song, once=bool(take.get("once")))
        if take.get("repeat") and song["loop"] and not take.get("once"):
            x = np.tile(x, (1, int(take["repeat"])))
    elif "legacy" in take:
        path = legacy_dir / take["legacy"]
        if not path.is_file():
            raise build_page.PageError(f"{path}: not captured yet (python tools/audio/legacy_capture.py)")
        x, rate = render.read_wav(path)
        if rate != engine.SR:
            raise build_page.PageError(f"{path}: {rate} Hz, not {engine.SR}")
        x = render.trim(x if x.shape[0] == 2 else np.repeat(x, 2, axis=0))
    else:
        raise build_page.PageError(f"a take needs one of sfx, song, song_data or legacy: {take}")
    if take.get("normalize"):          # bring a solo clip up to a set peak so candidates are equally loud
        x = x * (float(take["normalize"]) / (float(np.abs(x).max()) or 1.0))
    return cut(x, float(take["seconds"])) if take.get("seconds") else x


def take_label(take: dict) -> str:
    return take.get("caption") or take.get("sfx") or take.get("song") or take.get("legacy") or take["song_data"]["id"]


def expand(desc: dict, media: Path, legacy_dir: Path = legacy_capture.OUT) -> dict:
    """The description with every "takes" turned into "audio" files written under `media`."""
    out = {**desc, "cards": []}
    sfx_doc = render.load_sfx() if render.SFX_FILE.is_file() else None
    media.mkdir(parents=True, exist_ok=True)
    for card in desc.get("cards", []):
        if "takes" not in card:
            out["cards"].append(card)
            continue
        audio = []
        for i, take in enumerate(card["takes"]):
            x = take_sound(take, sfx_doc, legacy_dir)
            seconds = x.shape[1] / engine.SR
            name = f"{card.get('id', 'card')}_{i + 1}" + (".mp3" if seconds > LONG else ".wav")
            if seconds > LONG:
                write_mp3(x, media / name)
            else:
                render.write_wav(x, media / name)
            audio.append({"path": name, "caption": f"{take_label(take)} ({seconds:.1f} s)"})
        out["cards"].append({**{k: v for k, v in card.items() if k != "takes"}, "audio": audio})
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Build an approval page of sounds.")
    ap.add_argument("description", type=Path)
    ap.add_argument("--name")
    ap.add_argument("--out", type=Path, default=build_page.PAGES)
    a = ap.parse_args(argv)
    folder = a.out / (a.name or a.description.stem)
    try:
        plain = expand(json.loads(a.description.read_text(encoding="utf-8")), folder / "media")
        (folder / "media" / "description.json").write_bytes((json.dumps(plain, indent=1) + "\n").encode("utf-8"))
        page = build_page.build(plain, folder / "media")
    except build_page.PageError as e:
        print(f"Cannot build the page: {e}")
        return 1
    target = folder / "index.html"
    target.write_bytes(page.encode("utf-8"))
    print(f"{target} ({len(page) // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
