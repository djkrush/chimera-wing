"""Brings the browser game's finished pictures across as the new game's starting art (placeholders).

  python tools/legacy_export/import.py                     the CHIMERA, Earth's seven enemies, the font, a screenshot
  python tools/legacy_export/import.py --enemies drone,tank   other enemy types as well as or instead of Earth's
  python tools/legacy_export/import.py --no-godot           do not have Godot import the new files

How: a local server serves legacy/ unchanged and adds two scripts to its page in memory only: a prelude (the
play random source in place of Math.random, and the game's own frame loop stopped) and export.js, which posts
each picture back as a PNG. Headless Chrome or Edge opens the page (CHIMERA_BROWSER names another browser).

Written:
  assets/placeholder/ships/, enemies/, font/   the pictures, each passed through the converter's alpha and
                                               15-bit steps and then its check
  data/art/font.json                           the font sheet's layout
Once the owner has approved the font (assets/font/font.png, `approved` in the registry) the font and its layout
are left alone.
  data/art/registry.json                       every picture added as `placeholder` (an approved one stays so)
  tools/out/art/legacy/screenshot.png, .json   a stage with the ship left out, for approval pages (not in git)

The plan is docs/designs/phase-c.md (section 2).
"""
import argparse
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
sys.path.insert(0, str(ROOT / "tools"))
import snes_convert
import godot_path

LEGACY = ROOT / "legacy"
EXPORT_JS = Path(__file__).resolve().parent / "export.js"
ASSETS = ROOT / "assets/placeholder"
PREFIX = "assets/placeholder/"
REGISTRY = ROOT / "data/art/registry.json"
FONT_LAYOUT = ROOT / "data/art/font.json"
FONT_HOME = "assets/font/font.png"      # where the font lives once the owner has approved it
OUT = ROOT / "tools/out/art/legacy"
FORMS = ("fighter", "guardian", "battloid")
FORM_NAMES = {"fighter": "Fighter", "guardian": "Guardian", "battloid": "Battloid"}
EARTH_ENEMIES = ("fighter", "bomber", "methyl", "gunship", "sniper", "heavy", "sam")
FONT_CELL = (8, 10)
FONT_COLUMNS = 16
FONT_ADVANCE = 8
FONT_COLOR = "white"
PLAY_TICKS = 420
SEED = 1
BROWSERS = (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")
MIME = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8"}

PRELUDE = """'use strict';
// Added by tools/legacy_export/import.py. The play random source (xorshift32) in place of Math.random, so the
// screenshot is the same every time; and no frame loop, so the game moves only when export.js steps it.
(() => {
  let seed = __SEED__ >>> 0;
  Math.random = () => { seed ^= seed << 13; seed >>>= 0; seed ^= seed >>> 17; seed ^= seed << 5; seed >>>= 0; return seed / 4294967296; };
  window.requestAnimationFrame = () => 0;
})();
"""


class ImportError_(ValueError):
    """Something the import cannot go on with; the message says what."""


def manifest(enemies: tuple[str, ...] = EARTH_ENEMIES) -> dict[str, str]:
    """Every sprite the page is asked for: its name as posted (the path under assets/placeholder/ without
    `.png`) to the note its registry entry carries."""
    out: dict[str, str] = {}
    for form in FORMS:
        base, name = f"ships/chimera_{form}", f"CHIMERA {FORM_NAMES[form]}"
        out[f"{base}_top"] = f"{name} from above (the browser game's sprite)"
        for side, word in (("l", "left"), ("r", "right")):
            for step, amount in ((1, "half"), (2, "full")):
                out[f"{base}_top_bank_{side}{step}"] = f"{name} banking {word}, {amount} (the browser game's sprite)"
        out[f"{base}_side"] = f"{name} from the side (the browser game's sprite)"
    for enemy in enemies:
        for view, word in (("top", "from above"), ("side", "from the side")):
            for frame in (0, 1):
                out[f"enemies/{enemy}_{view}_{frame}"] = f"Enemy {enemy} {word}, engine frame {frame} (the browser game's sprite)"
    out["font/legacy_font"] = "The browser game's font, drawn onto a sheet (layout: data/art/font.json)"
    return out


def font_chars(source: str) -> str:
    """The characters of NES.FONT in legacy/js/nes.js, in the order they are written there."""
    start = source.index("const FONT = {")
    block = source[start:source.index("};", start)]
    found = re.findall(r"""(?:\b([A-Z0-9])|'(.)'|"(.)"): \[""", block)
    return "".join(a or b or c for a, b, c in found)


def page(index_html: str) -> str:
    """The browser game's page with the prelude before its first script and export.js after its last."""
    first = '<script src="js/nes.js"></script>'
    if first not in index_html or "</body>" not in index_html:
        raise ImportError_("legacy/index.html is not as expected: no nes.js script tag or no </body>")
    return (index_html.replace(first, '<script src="/__prelude.js"></script>\n' + first, 1)
            .replace("</body>", '<script src="/__export.js"></script>\n</body>', 1))


def config(enemies: tuple[str, ...], chars: str) -> dict:
    return {"forms": list(FORMS), "enemies": list(enemies), "fontChars": chars, "fontColor": FONT_COLOR,
            "fontCell": list(FONT_CELL), "fontColumns": FONT_COLUMNS, "playTicks": PLAY_TICKS, "maxTicks": 6000}


def legacy_file(url_path: str, legacy: Path = LEGACY) -> Path | None:
    """The file under legacy/ a URL path names, or None if it names anything else."""
    rel = url_path.lstrip("/")
    target = (legacy / rel).resolve()
    if not rel or legacy.resolve() not in target.parents or not target.is_file():
        return None
    return target


def decode(png: bytes) -> np.ndarray:
    with Image.open(io.BytesIO(png)) as im:
        return np.array(im.convert("RGBA"), dtype=np.uint8)


def sprite(name: str, png: bytes) -> np.ndarray:
    """A posted sprite within the rules: alpha cut and 15-bit, then checked."""
    pixels = snes_convert.harden(decode(png))
    faults = snes_convert.check(pixels)
    if faults or not np.any(pixels[..., 3]):
        raise ImportError_(f"{name}: {'; '.join(faults) or 'an empty picture'}")
    return pixels


def font_layout(chars: str, sheet: np.ndarray) -> dict:
    rows = -(-len(chars) // FONT_COLUMNS)
    if sheet.shape[:2] != (rows * FONT_CELL[1], FONT_COLUMNS * FONT_CELL[0]):
        raise ImportError_(f"the font sheet is {sheet.shape[1]} x {sheet.shape[0]}, not what {len(chars)} characters need")
    return {"image": PREFIX + "font/legacy_font.png", "cell": list(FONT_CELL), "columns": FONT_COLUMNS,
            "advance": FONT_ADVANCE, "chars": chars}


def registry_with(reg: dict, notes: dict[str, str]) -> dict:
    """The registry with these pictures (paths from the repository root) added as placeholders. An entry that is
    already approved is left exactly as it is."""
    assets = dict(reg["assets"])
    for path, note in notes.items():
        if assets.get(path, {}).get("status") != "approved":
            assets[path] = {"status": "placeholder", "note": note}
    return {**reg, "assets": dict(sorted(assets.items()))}


def find_browser() -> str:
    override = os.environ.get("CHIMERA_BROWSER")
    for path in ([override] if override else []) + list(BROWSERS):
        if path and Path(path).is_file():
            return path
    raise FileNotFoundError("no Chrome or Edge found; set CHIMERA_BROWSER to the browser's program")


def capture(enemies: tuple[str, ...], seconds: float = 180.0) -> dict:
    """Runs the page. Returns {"files": {name: png bytes}, "font": {...}, "shot": {...}}."""
    wanted = set(manifest(enemies)) | {"screenshot"}
    cfg = config(enemies, font_chars((LEGACY / "js/nes.js").read_text(encoding="utf-8")))
    got: dict = {"files": {}, "font": None, "shot": None, "text": ""}
    done = threading.Event()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:
            pass

        def _send(self, body: bytes, kind: str) -> None:
            self.send_response(200)
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/index.html":
                self._send(page((LEGACY / "index.html").read_text(encoding="utf-8")).encode("utf-8"), MIME[".html"])
            elif path == "/__prelude.js":
                self._send(PRELUDE.replace("__SEED__", str(SEED)).encode("utf-8"), MIME[".js"])
            elif path == "/__export.js":
                self._send(EXPORT_JS.read_text(encoding="utf-8").replace("__CONFIG__", json.dumps(cfg)).encode("utf-8"), MIME[".js"])
            elif (target := legacy_file(path)) is not None:
                self._send(target.read_bytes(), MIME.get(target.suffix, "application/octet-stream"))
            else:
                self.send_error(404)

        def do_POST(self) -> None:
            url = urlparse(self.path)
            body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            if url.path == "/save":
                name = parse_qs(url.query).get("name", [""])[0]
                if name not in wanted:
                    self.send_error(400)
                    return
                got["files"][name] = body
            elif url.path in ("/font", "/shot"):
                got[url.path[1:]] = json.loads(body.decode("utf-8"))
            elif url.path == "/done":
                got["text"] = body.decode("utf-8", "replace")
                done.set()
            self._send(b"ok", "text/plain")

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}/index.html?stage=1"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        browser = subprocess.Popen([find_browser(), "--headless=new", "--disable-gpu", "--no-first-run",
                                    "--no-default-browser-check", "--window-size=1280,800", f"--user-data-dir={profile}", url],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            finished = done.wait(seconds)
        finally:
            if os.name == "nt":
                subprocess.run(["taskkill", "/PID", str(browser.pid), "/T", "/F"], capture_output=True)
            else:
                browser.kill()
            browser.wait(timeout=30)
            server.shutdown()
            time.sleep(0.5)
    if not finished:
        raise ImportError_(f"the browser did not finish in {seconds:.0f} s")
    if got["text"] != "ok":
        raise ImportError_("the export page failed: " + got["text"])
    missing = sorted(wanted - set(got["files"]))
    if missing or not got["font"] or not got["shot"]:
        raise ImportError_("the export page left out: " + ", ".join(missing or ["the font or the screenshot's position"]))
    return got


def write(got: dict, enemies: tuple[str, ...], assets: Path = ASSETS, registry: Path = REGISTRY,
          layout: Path = FONT_LAYOUT, out: Path = OUT) -> list[str]:
    """Checks and writes everything a capture returned. Returns the registered paths."""
    notes = manifest(enemies)
    pictures = {name: sprite(name, got["files"][name]) for name in notes}
    font = font_layout(got["font"]["chars"], pictures["font/legacy_font"])
    reg = json.loads(registry.read_text(encoding="utf-8"))
    if reg["assets"].get(FONT_HOME, {}).get("status") == "approved":      # his font: not a placeholder any more
        del notes["font/legacy_font"], pictures["font/legacy_font"]
    else:
        layout.write_bytes((json.dumps(font, indent=1, ensure_ascii=True) + "\n").encode("utf-8"))
    for name, pixels in pictures.items():
        snes_convert.save(pixels, assets / (name + ".png"))
    paths = {PREFIX + name + ".png": note for name, note in notes.items()}
    registry.write_bytes((json.dumps(registry_with(reg, paths), indent=1) + "\n").encode("utf-8"))
    out.mkdir(parents=True, exist_ok=True)
    shot = decode(got["files"]["screenshot"])
    shot[..., 3] = 255
    snes_convert.save(shot, out / "screenshot.png")
    (out / "screenshot.json").write_bytes((json.dumps(got["shot"], indent=1) + "\n").encode("utf-8"))
    return sorted(paths)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Bring the browser game's pictures across as placeholders.")
    ap.add_argument("--enemies", default=",".join(EARTH_ENEMIES), help="enemy types, comma separated")
    ap.add_argument("--no-godot", action="store_true")
    a = ap.parse_args(argv)
    enemies = tuple(e for e in a.enemies.split(",") if e)
    try:
        paths = write(capture(enemies), enemies)
    except (ImportError_, FileNotFoundError) as e:
        print(f"Cannot import: {e}")
        return 1
    print(f"{len(paths)} pictures under {PREFIX}, registered as placeholders; the screenshot is in {OUT.relative_to(ROOT).as_posix()}/")
    if not a.no_godot:
        done = subprocess.run([godot_path.find(), "--headless", "--path", str(ROOT), "--import"], capture_output=True, text=True)
        print("Godot imported the new files" if done.returncode == 0 else "Godot's import failed: run tools/godot.sh --headless --import")
        return done.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
