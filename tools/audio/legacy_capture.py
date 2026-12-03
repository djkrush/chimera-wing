"""Captures the browser game's own sound, and measures the sound tool against it.

  python tools/audio/legacy_capture.py                       capture the bank, every effect and every song
  python tools/audio/legacy_capture.py --sfx shoot,die --songs mission
  python tools/audio/legacy_capture.py --compare             no capture: render the same with the tool, print the match
  python tools/audio/legacy_capture.py --fixture             no capture: rewrite the test fixture from the captured songs

How: a small page and `legacy/js/audio.js` (served unchanged, never edited) are opened in headless Chrome or
Edge. The page swaps the live sound output for an offline one, so the engine renders straight into a buffer:
no speakers, no microphone, and the same result every time. `Math.random` is replaced by the tool's seeded
source, so the browser's instruments are the tool's instruments and the two can be compared number by number.

Written under tools/out/audio/legacy/ (never in git):
  bank/<name>.npy       the 27 decoded instrument samples
  sfx/<name>.wav        each effect, through the echo of data/audio/sfx.json, from its first sample
  songs/<name>.wav      each song, one pass from silence with its tail
  songs.json            the seven songs as the browser game holds them

Set CHIMERA_BROWSER to the browser's program to use another one. The plan is docs/designs/phase-b.md (section 5).
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine
import instruments
import render

ROOT = Path(__file__).resolve().parents[2]
LEGACY_JS = ROOT / "legacy/js/audio.js"
OUT = ROOT / "tools/out/audio/legacy"
FIXTURE = ROOT / "test/tools/fixtures/audio/legacy_songs.json"
SONG_OFFSET = 0.05      # the browser starts a song 50 ms after it is asked to
SFX_SECONDS = 5.0
BROWSERS = (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")

PAGE = r"""<!doctype html><meta charset="utf-8"><title>capture</title><body><script>
'use strict';
const CFG = __CONFIG__;
const RATE = CFG.rate;
let seed = CFG.seed >>> 0;
Math.random = function () {   // xorshift32, the sound tool's source
  seed ^= seed << 13; seed >>>= 0; seed ^= seed >>> 17; seed ^= seed << 5; seed >>>= 0;
  return seed / 4294967296;
};
let ctx = null, frames = RATE, made = [];
window.AudioContext = function () {   // the engine's `new AudioContext()` gets an offline one
  ctx = new OfflineAudioContext(2, frames, RATE);
  const create = ctx.createBuffer.bind(ctx);
  ctx.createBuffer = (...a) => { const b = create(...a); made.push(b); return b; };
  return ctx;
};
window.addEventListener('unhandledrejection', e => e.preventDefault());   // resume() before rendering starts

const post = (name, body, extra = '') => fetch('/save?name=' + encodeURIComponent(name) + extra, { method: 'POST', body });
const log = text => fetch('/log', { method: 'POST', body: String(text) });

function fresh(source, seconds) {
  seed = CFG.seed >>> 0; made = []; frames = Math.ceil(seconds * RATE);
  const S = new Function(source + '\nreturn Sound;')();
  S.unlock();
  return S;
}
function interleaved(buf, from = 0) {
  const l = buf.getChannelData(0), r = buf.getChannelData(1), out = new Float32Array((buf.length - from) * 2);
  for (let i = from; i < buf.length; i++) { out[(i - from) * 2] = l[i]; out[(i - from) * 2 + 1] = r[i]; }
  return out;
}
async function main() {
  const source = await (await fetch('/audio.js')).text();
  if (CFG.bank) {
    fresh(source, 1);
    for (let i = 0; i < made.length; i++) await post('bank/' + i + '.f32', made[i].getChannelData(0));
  }
  let S = fresh(source, 1);
  await post('songs.json', JSON.stringify(S.SONGS));
  const steps = def => Math.max(...def.tracks.map(tr => tr.notes.trim().split(/\s+/).reduce((n, tok) => n + (parseInt(tok.split(':')[1], 10) || 1), 0)));
  const lengths = {};
  for (const [name, def] of Object.entries(S.SONGS)) lengths[name] = steps(def) * def.step;
  for (const name of CFG.sfx) {
    S = fresh(source, CFG.sfxSeconds + 1);
    S.playSong({ step: 0.1, loop: false, echo: CFG.sfxEcho, tracks: [] });   // sets the echo, plays nothing
    const at = 188 * 128 / RATE;   // half a second in, on a block boundary, so the compressor has settled
    let start = 0;
    ctx.suspend(at).then(() => { start = Math.round(ctx.currentTime * RATE); S.sfx(name); ctx.resume(); });
    const buf = await ctx.startRendering();
    await post('sfx/' + name + '.f32', interleaved(buf, start), '&channels=2');
    await log('sfx ' + name);
  }
  const defs = { ...S.SONGS, ...CFG.custom };
  for (const [name, def] of Object.entries(CFG.custom)) lengths[name] = steps(def) * def.step;
  for (const name of CFG.songs.concat(Object.keys(CFG.custom))) {
    S = fresh(source, lengths[name] + CFG.songTail + 1);
    const every = 32 * 128;   // the game calls update() every frame; every 85 ms is ample for its 200 ms look-ahead
    const from = 188 * 128;   // as for the effects: start once the compressor has settled
    ctx.suspend(from / RATE).then(() => { S.playSong({ ...defs[name], loop: false }); S.update(); ctx.resume(); });   // one pass
    for (let f = from + every; f < frames; f += every) ctx.suspend(f / RATE).then(() => { S.update(); ctx.resume(); });
    const buf = await ctx.startRendering();
    await post('songs/' + name + '.f32', interleaved(buf, from), '&channels=2');
    await log('song ' + name);
  }
  await fetch('/done', { method: 'POST', body: 'ok' });
}
main().catch(e => fetch('/done', { method: 'POST', body: 'ERROR ' + (e && e.stack || e) }));
</script></body>
"""


def find_browser() -> str:
    override = os.environ.get("CHIMERA_BROWSER")
    for path in ([override] if override else []) + list(BROWSERS):
        if path and Path(path).is_file():
            return path
    raise FileNotFoundError("no Chrome or Edge found; set CHIMERA_BROWSER to the browser's program")


def page(config: dict) -> str:
    return PAGE.replace("__CONFIG__", json.dumps(config))


def save(name: str, body: bytes, channels: int, out: Path = OUT) -> Path:
    """Stores one thing the page posted: raw 32-bit floats become a WAV (sound) or a .npy (an instrument)."""
    target = out / name
    target.parent.mkdir(parents=True, exist_ok=True)
    if not name.endswith(".f32"):
        target.write_bytes(body)
        return target
    data = np.frombuffer(body, dtype="<f4").astype(np.float64)
    if name.startswith("bank/"):
        target = out / "bank" / f"{instruments.NAMES[int(Path(name).stem)]}.npy"
        np.save(target, data)
        return target
    target = target.with_suffix(".wav")
    render.write_wav(data.reshape(-1, channels).T, target, mono_if_same=False)
    return target


def from_song(song: dict) -> dict:
    """A song file as the browser engine wants it, so the old engine can play a new song."""
    tracks = []
    for tr in song["tracks"]:
        out = {k: v for k, v in tr.items() if k not in ("notes", "bend_t")}
        if "bend_t" in tr:
            out["bendT"] = tr["bend_t"]
        out["notes"] = " ".join(render.tokens(tr))
        tracks.append(out)
    return {"step": render.step_of(song), "loop": song["loop"], "echo": {**engine.DEFAULT_ECHO, **song.get("echo", {})}, "tracks": tracks}


def capture(sfx: list[str], songs: list[str], bank: bool = True, seconds: float = 600.0,
            custom: dict[str, dict] | None = None) -> None:
    """Runs the capture page. `custom` is song files by name, played by the browser engine as well."""
    doc = render.load_sfx()
    config = {"seed": instruments.SEED, "rate": engine.SR, "bank": bank, "sfx": sfx, "songs": songs,
              "sfxEcho": doc["echo"], "sfxSeconds": SFX_SECONDS, "songTail": 4.0,
              "custom": {name: from_song(song) for name, song in (custom or {}).items()}}
    done = threading.Event()
    result = {"text": ""}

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
            if path == "/capture.html":
                self._send(page(config).encode("utf-8"), "text/html; charset=utf-8")
            elif path == "/audio.js":
                self._send(LEGACY_JS.read_bytes(), "text/javascript; charset=utf-8")
            else:
                self.send_error(404)

        def do_POST(self) -> None:
            url = urlparse(self.path)
            body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
            if url.path == "/save":
                q = parse_qs(url.query)
                name = q["name"][0]
                if ".." in name or name.startswith("/"):
                    self.send_error(400)
                    return
                save(name, body, int(q.get("channels", ["1"])[0]))
            elif url.path == "/log":
                print("  " + body.decode("utf-8", "replace"), flush=True)
            elif url.path == "/done":
                result["text"] = body.decode("utf-8", "replace")
                done.set()
            self._send(b"ok", "text/plain")

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_address[1]}/capture.html"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        browser = subprocess.Popen([find_browser(), "--headless=new", "--disable-gpu", "--no-first-run",
                                    "--no-default-browser-check", f"--user-data-dir={profile}", url],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            finished = done.wait(seconds)
        finally:
            subprocess.run(["taskkill", "/PID", str(browser.pid), "/T", "/F"], capture_output=True) if os.name == "nt" else browser.kill()
            browser.wait(timeout=30)
            server.shutdown()
            time.sleep(0.5)
    if not finished:
        raise RuntimeError(f"the browser did not finish in {seconds:.0f} s")
    if result["text"] != "ok":
        raise RuntimeError("the capture page failed: " + result["text"])


# ---- the browser game's songs as data ------------------------------------------------------------------------------
def to_song(name: str, legacy: dict) -> dict:
    """One of the browser game's songs (as `arrange` leaves it) in the song format, a bar to a line."""
    tracks = []
    for tr in legacy["tracks"]:
        lines, line, steps = [], [], 0
        for tok in tr["notes"].split():
            line.append(tok if ":" in tok else tok + ":1")
            steps += int(line[-1].rpartition(":")[2])
            if steps % 16 == 0:
                lines.append(" ".join(line))
                line = []
        if line:
            lines.append(" ".join(line))
        out = {"inst": tr["inst"]}
        for key, new in (("vol", "vol"), ("pan", "pan"), ("echo", "echo"), ("gate", "gate"), ("bend", "bend"),
                         ("bendT", "bend_t"), ("vib", "vib")):
            if key in tr:
                out[new] = tr[key]
        out["notes"] = lines
        tracks.append(out)
    song = {"version": 1, "id": name, "title": f"The browser game's '{name}'", "step": legacy["step"], "loop": bool(legacy["loop"])}
    if legacy.get("echo"):
        song["echo"] = legacy["echo"]
    song["tracks"] = tracks
    return song


def legacy_songs(source: Path | None = None) -> dict[str, dict]:
    """The browser game's songs in the song format: from the last capture, or else from the test fixture."""
    source = source or OUT / "songs.json"
    if source.is_file():
        return {name: to_song(name, s) for name, s in json.loads(source.read_text(encoding="utf-8")).items()}
    return json.loads(FIXTURE.read_text(encoding="utf-8"))["songs"]


def write_fixture() -> None:
    FIXTURE.parent.mkdir(parents=True, exist_ok=True)
    doc = {"version": 1, "note": "The browser game's seven songs as data, written by tools/audio/legacy_capture.py --fixture. "
           "A reference and a test of the song format; nothing here is in the new game.", "songs": legacy_songs(OUT / "songs.json")}
    FIXTURE.write_bytes((json.dumps(doc, indent=1) + "\n").encode("utf-8"))
    print(FIXTURE.relative_to(ROOT).as_posix())


# ---- the comparison ----------------------------------------------------------------------------------------------------
def match(ours: np.ndarray, theirs: np.ndarray, lead: int = 0) -> dict:
    """How closely two renderings agree: level difference in dB (ours minus theirs), the correlation, and the
    sample shift (theirs later is positive) at which the correlation is best. `lead` samples are first cut off
    the front of theirs: the browser's compressor delays everything by 6 ms, and the tool takes that out."""
    theirs = theirs[..., lead:]
    n = min(ours.shape[-1], theirs.shape[-1])
    a, b = ours[..., :n].reshape(-1, n), theirs[..., :n].reshape(-1, n)
    ra, rb = float(np.sqrt((a ** 2).mean())), float(np.sqrt((b ** 2).mean()))
    best = (-2.0, 0)
    for shift in range(-4, 5):
        x = a[:, max(0, -shift):n - max(0, shift)]
        y = b[:, max(0, shift):n - max(0, -shift)]
        den = float(np.sqrt((x ** 2).sum() * (y ** 2).sum()))
        c = float((x * y).sum() / den) if den else 0.0
        if c > best[0]:
            best = (c, shift)
    return {"level_db": 20 * np.log10(ra / rb) if ra and rb else float("nan"), "corr": best[0], "shift": best[1]}


def compare(sfx: list[str], songs: list[str]) -> list[tuple[str, dict]]:
    rows = []
    bank = instruments.bank()
    lead = int(engine.COMP["predelay"] * engine.SR)
    for name in instruments.NAMES:
        path = OUT / "bank" / f"{name}.npy"
        if path.is_file():
            rows.append((f"instrument {name}", match(bank[name].data, np.load(path))))
    doc = render.load_sfx()
    for name in sfx:
        path = OUT / "sfx" / f"{name}.wav"
        if path.is_file() and not any(isinstance(v["hz"], list) for v in doc["sfx"][name]["voices"]):
            rows.append((f"effect {name}", match(render.render_sfx(doc, name, keep_tail=True), render.read_wav(path)[0], lead)))
    library = legacy_songs()
    for name in songs:
        path = OUT / "songs" / f"{name}.wav"
        if path.is_file() and name in library:
            ours = render.render_song(library[name], once=True, keep_tail=True, offset=SONG_OFFSET)
            rows.append((f"song {name}", match(ours, render.read_wav(path)[0], lead)))
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Capture the browser game's sound; compare the sound tool with it.")
    ap.add_argument("--sfx", help="effect names, comma separated (default: all)")
    ap.add_argument("--songs", help="song names, comma separated (default: all)")
    ap.add_argument("--compare", action="store_true")
    ap.add_argument("--fixture", action="store_true")
    a = ap.parse_args(argv)
    all_sfx = sorted(render.load_sfx()["sfx"])
    sfx = a.sfx.split(",") if a.sfx else ([] if a.songs else all_sfx)
    try:
        if a.fixture:
            write_fixture()
            return 0
        if not a.compare:
            known = ["title", "stage", "boss", "mission", "base", "gameover", "victory"]
            songs = a.songs.split(",") if a.songs else ([] if a.sfx else known)
            print(f"Capturing {len(sfx)} effects and {len(songs)} songs from the browser game ...", flush=True)
            capture(sfx, songs)
            print(f"Written under {OUT.relative_to(ROOT).as_posix()}/")
            return 0
        songs = a.songs.split(",") if a.songs else ([] if a.sfx else sorted(p.stem for p in (OUT / "songs").glob("*.wav")))
        print(f"{'what':<24}{'level dB':>9}{'match':>9}{'shift':>7}")
        for what, m in compare(sfx, songs):
            print(f"{what:<24}{m['level_db']:>+9.2f}{m['corr']:>9.4f}{m['shift']:>7d}")
        return 0
    except (RuntimeError, FileNotFoundError, ValueError) as e:
        print(f"Cannot do that: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
