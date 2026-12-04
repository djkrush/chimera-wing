"""Installs the songs and effects the owner chose into assets/audio/ and marks them approved in the registry.

  python tools/audio/install.py            render what data/audio/chosen.json lists, remove what it no longer lists,
                                           update data/art/registry.json, import into Godot and set the loop flags
  python tools/audio/install.py --check    exit 1 if assets/audio/ or the registry is not what chosen.json lists

data/audio/chosen.json is the record of his choices (docs/decisions.md has his words):
  { "version": 1,
    "music": [ { "song": "take_b_progressive", "use": "top-down stages, planet 1" },       a looping song or a one-shot
               { "song": "stage", "legacy": true, "use": "stage start" } ],                one of the browser game's own
                                                                                           songs (data/audio/legacy/)
    "sfx":   [ { "sfx": "shoot", "use": "Fighter twin cannon" } ] }

A song goes to assets/audio/music/<id>.ogg (Ogg Vorbis, 48 kHz, stereo), an effect to assets/audio/sfx/<name>.wav
(one file a variant). Only a song whose every instrument he approved or has on trial in that song is installed
(compose.unapproved); a `legacy` song is the browser game's, in its old sound, as the effects are. Nothing is
installed that he has not chosen. A looping song's file is a first pass from silence followed by the loop
(render.render_intro_loop), so it starts clean; its Godot import file gets loop=true and loop_offset: Godot
writes the import file, this tool sets the two values and has Godot import again.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "tools"))
import compose
import render

CHOSEN = ROOT / "data/audio/chosen.json"
ASSETS = ROOT / "assets/audio"
REGISTRY = ROOT / "data/art/registry.json"
LEGACY = ROOT / "data/audio/legacy"
PREFIX = "assets/audio/"


class InstallError(Exception):
    pass


def song_of(entry: dict, songs: Path, legacy: Path = LEGACY) -> dict:
    return render.load_song((legacy if entry.get("legacy") else songs) / f"{entry['song']}.json")


def loop_offset(song: dict) -> float:
    return round(render.song_steps(song) * render.step_of(song), 4)


def load_chosen(path: Path = CHOSEN, songs: Path = render.SONG_DIR, sfx: dict | None = None) -> dict:
    """The manifest, checked: every song has its file and only usable instruments, every effect exists."""
    doc = json.loads(path.read_text(encoding="utf-8"))
    sfx = sfx if sfx is not None else render.load_sfx()
    bad = [] if doc.get("version") == 1 else ["version must be 1"]
    seen = set()
    for kind, key in (("music", "song"), ("sfx", "sfx")):
        for entry in doc.get(kind, []):
            name = entry.get(key) if isinstance(entry, dict) else None
            if not name or not entry.get("use"):
                bad.append(f"{kind}: every entry needs '{key}' and 'use' ({entry})")
            elif (kind, name) in seen:
                bad.append(f"{kind}: '{name}' is listed twice")
            elif kind == "music" and not ((LEGACY if entry.get("legacy") else songs) / f"{name}.json").is_file():
                bad.append(f"music: there is no song '{name}' in {'data/audio/legacy' if entry.get('legacy') else songs.name}/")
            elif kind == "music" and not entry.get("legacy") and compose.unapproved(song_of(entry, songs)):
                bad.append(f"music: '{name}' uses instruments the owner has not approved: {compose.unapproved(song_of(entry, songs))}")
            elif kind == "sfx" and name not in sfx["sfx"]:
                bad.append(f"sfx: there is no effect '{name}' in sfx.json")
            seen.add((kind, name))
    if bad:
        raise InstallError("; ".join(bad))
    return doc


def wanted(doc: dict, sfx: dict) -> dict[str, tuple]:
    """Every file the manifest asks for: path under assets/audio/ -> (kind, name, variant, use)."""
    out = {f"music/{e['song']}.ogg": ("music", e, 0, e["use"]) for e in doc.get("music", [])}
    for e in doc.get("sfx", []):
        for stem, variant in render.sfx_files(sfx, e["sfx"]):
            out[f"sfx/{stem}.wav"] = ("sfx", e["sfx"], variant, e["use"])
    return out


def present(assets: Path) -> set[str]:
    return {f.relative_to(assets).as_posix() for f in assets.rglob("*") if f.is_file() and f.suffix in (".ogg", ".wav")}


def registry_with(reg: dict, files: dict[str, tuple]) -> dict:
    """The registry with exactly these sounds under assets/audio/, each approved; other entries untouched."""
    assets = {p: e for p, e in reg["assets"].items() if not p.startswith(PREFIX)}
    assets.update({PREFIX + rel: {"status": "approved", "note": use} for rel, (_, _, _, use) in files.items()})
    return {**reg, "assets": dict(sorted(assets.items()))}


def problems(doc: dict, sfx: dict, assets: Path = ASSETS, registry: Path = REGISTRY, songs: Path = render.SONG_DIR) -> list[str]:
    """What differs between the manifest and what is installed, as sentences."""
    files, have = wanted(doc, sfx), present(assets)
    out = [f"{PREFIX}{rel} is chosen but not installed" for rel in sorted(set(files) - have)]
    out += [f"{PREFIX}{rel} is installed but not chosen" for rel in sorted(have - set(files))]
    reg = json.loads(registry.read_text(encoding="utf-8"))
    if registry_with(reg, files) != reg:
        out.append(f"{registry.name} does not list exactly the chosen sounds as approved")
    for rel, (kind, name, _, _) in files.items():
        imported = assets / (rel + ".import")
        if kind == "music" and rel in have and song_of(name, songs)["loop"]:
            text = imported.read_text(encoding="utf-8") if imported.is_file() else ""
            if "loop=true" not in text or f"loop_offset={loop_offset(song_of(name, songs))}\n" not in text:
                out.append(f"{PREFIX}{rel} is a looping song and its import file does not say loop=true and loop_offset={loop_offset(song_of(name, songs))}")
    return out


def set_loops(doc: dict, assets: Path, songs: Path) -> list[Path]:
    """Sets loop=true and the loop offset in the import file of every looping song; returns the files changed."""
    changed = []
    for e in doc.get("music", []):
        imported = assets / f"music/{e['song']}.ogg.import"
        song = song_of(e, songs)
        if song["loop"] and imported.is_file():
            text = imported.read_text(encoding="utf-8")
            new = re.sub(r"^loop=(false|true)$", "loop=true", text, flags=re.M)
            new = re.sub(r"^loop_offset=.*$", f"loop_offset={loop_offset(song)}", new, flags=re.M)
            if new != text:
                imported.write_bytes(new.encode("utf-8"))
                changed.append(imported)
    return changed


def godot_import() -> None:
    import godot_path
    subprocess.run([godot_path.find(), "--headless", "--path", str(ROOT), "--import"], check=True, capture_output=True)


def install(doc: dict, sfx: dict, assets: Path = ASSETS, registry: Path = REGISTRY, songs: Path = render.SONG_DIR, godot: bool = True) -> list[str]:
    """Renders every chosen sound, removes every other sound under `assets`, rewrites the registry; with `godot`,
    imports and sets the loop flags. Returns what it did, a line a file."""
    files, log = wanted(doc, sfx), []
    for rel in sorted(present(assets) - set(files)):
        for f in (assets / rel, assets / (rel + ".import")):
            f.unlink(missing_ok=True)
        log.append(f"removed {PREFIX}{rel}")
    for rel, (kind, name, variant, _) in files.items():
        target = assets / rel
        if kind == "music":
            song = song_of(name, songs)
            x = render.render_intro_loop(song)[0] if song["loop"] else render.render_song(song)
        else:
            x = render.render_sfx(sfx, name, variant)
        target.parent.mkdir(parents=True, exist_ok=True)
        render.write(x, target) if kind == "music" else render.write_wav(x, target)
        log.append(f"{PREFIX}{rel} ({x.shape[1] / 48000:.2f} s)")
    reg = json.loads(registry.read_text(encoding="utf-8"))
    registry.write_bytes((json.dumps(registry_with(reg, files), indent=1) + "\n").encode("utf-8"))
    if godot:
        set_loops(doc, assets, songs)              # a song installed before: its import file is there to correct
        godot_import()
        changed = set_loops(doc, assets, songs)    # a new song: Godot has just written its import file
        if changed:
            for imported in changed:               # Godot does not always import again for a changed import file alone
                for stamp in (ROOT / ".godot/imported").glob(imported.name.removesuffix(".import") + "-*.md5"):
                    stamp.unlink()
            godot_import()
    return log


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Install the chosen songs and effects.")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    try:
        sfx = render.load_sfx()
        doc = load_chosen(sfx=sfx)
        if not a.check:
            for line in install(doc, sfx):
                print(line)
        bad = problems(doc, sfx)
    except (InstallError, OSError, ValueError, subprocess.CalledProcessError) as e:
        print(f"Cannot install: {e}")
        return 1
    for line in bad:
        print("PROBLEM: " + line)
    print("assets/audio/ is what data/audio/chosen.json lists" if not bad else f"{len(bad)} to fix (python tools/audio/install.py)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
