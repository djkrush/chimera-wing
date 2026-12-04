"""The sound tool: turns song files and the sound-effect file into audio files.

  python tools/audio/render.py song <song.json> [-o out.ogg|out.wav] [--once]
  python tools/audio/render.py sfx <name> [-o folder]        one effect (all its variants) as WAV
  python tools/audio/render.py sfx --all [-o folder]
  python tools/audio/render.py check                         every data file under data/audio/ against the rules

Output goes to tools/out/audio/ unless -o says otherwise. A looping song is written as one seamless loop;
--once renders it as a single pass from silence with its tail (how the browser game's first pass sounds).
Nothing here installs a file in the game: that is tools/audio/install.py, after the owner has chosen.

The formats are in docs/designs/phase-b.md (section 4); the engine is tools/audio/engine.py and the instruments
tools/audio/instruments.py. The same input always gives the same samples.
"""
import argparse
import json
import math
import re
import subprocess
import sys
import wave
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import engine
import hifi
import instruments

ROOT = Path(__file__).resolve().parents[2]
SFX_FILE = ROOT / "data/audio/sfx.json"
SONG_DIR = ROOT / "data/audio/songs"
OUT = ROOT / "tools/out/audio"
SEMI = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
NOTE = re.compile(r"^([A-G]#?)([0-8])$")
# Kit letters: sample, volume, rate, pan.
KIT = {"K": ("kick", 1.0, 1.0, 0.0), "S": ("snare", 0.8, 1.0, 0.0), "G": ("snare", 0.28, 1.06, 0.0),
       "H": ("hat", 0.3, 1.0, 0.3), "O": ("ohat", 0.3, 1.0, 0.3), "C": ("crash", 0.5, 1.0, -0.35),
       "Y": ("ride", 0.3, 1.0, 0.35), "P": ("clap", 0.5, 1.0, -0.15)}
# The break kit (inst "kit2"): the second group's drums, with two toms.
KIT2 = {"K": ("bkick", 1.0, 1.0, 0.0), "S": ("bsnare", 0.85, 1.0, 0.0), "G": ("bsnare", 0.3, 1.05, 0.0),
        "H": ("bhat", 0.3, 1.0, 0.3), "O": ("bohat", 0.3, 1.0, 0.3), "C": ("crash", 0.5, 1.0, -0.35),
        "Y": ("ride", 0.3, 1.0, 0.35), "P": ("clap", 0.5, 1.0, -0.15), "T": ("tom", 0.7, 1.0, 0.2),
        "L": ("tom", 0.7, 0.75, -0.2)}
KITS = {"kit": KIT, "kit2": KIT2, **hifi.KITS}
ALL_NAMES = instruments.NAMES + hifi.NAMES
CHAINS = ("legacy", "clean")


def resolve(name: str, hz: float) -> instruments.Inst:
    """The sample that plays a note: an instrument of the first bank, or the right zone of a clean one."""
    return hifi.get(name).pick(hz) if name in hifi.NAMES else instruments.bank()[name]
RISER = "Z"
DEFAULT_GATE = 0.92
DEFAULT_TRACK_VOL = 0.3
SILENCE_DB = -70.0
ECHO_LIMITS = {"delay": (0.016, 0.24), "fb": (0.0, 0.9), "mix": (0.0, 1.0), "tone": (200.0, 20000.0)}
TRACK_KEYS = {"inst", "vol", "pan", "echo", "gate", "bend", "bend_t", "vib", "drive", "duck", "verb", "pitch", "name", "notes"}
VOICE_KEYS = {"inst", "hz", "dur", "vol", "pan", "echo", "delay", "slide", "bend", "bend_t", "vib", "swell", "env"}


def freq_of(name: str) -> float:
    m = NOTE.match(name)
    midi = (int(m.group(2)) + 1) * 12 + SEMI[m.group(1)]
    return 440 * 2 ** ((midi - 69) / 12)


# ---- songs -----------------------------------------------------------------------------------------------------
def tokens(track: dict) -> list[str]:
    notes = track.get("notes", [])
    return (" ".join(notes) if isinstance(notes, list) else str(notes)).split()


def parse_token(tok: str, kit: dict | bool) -> tuple[str | None, list[str], int, float] | str:
    """(borrowed instrument or None, note names, length in steps, loudness), or a sentence saying what is wrong.
    `kit` is the track's kit table (or True for the first kit), or False on a pitched track. A token is
    NAME:LEN or NAME:LEN:LOUD, LOUD a percent of the note's usual volume (1 to 200)."""
    if kit is True:
        kit = KIT
    parts = tok.split(":")
    if len(parts) not in (2, 3) or not parts[1].isdigit() or int(parts[1]) < 1:
        return f"'{tok}' needs a length of 1 or more after a colon"
    if len(parts) == 3 and not (parts[2].isdigit() and 1 <= int(parts[2]) <= 200):
        return f"'{tok}': loudness is a percent from 1 to 200"
    head, tail, loud = parts[0], parts[1], (int(parts[2]) / 100 if len(parts) == 3 else 1.0)
    inst = None
    if "@" in head:
        inst, head = head.split("@", 1)
        if inst not in ALL_NAMES:
            return f"'{tok}' borrows an instrument that does not exist"
    names = head.split("+")
    if names == ["R"]:
        return None, [], int(tail), loud
    for n in names:
        if kit and inst is None:
            if n not in kit and n != RISER:
                return f"'{tok}': '{n}' is not a kit letter ({' '.join(kit)} {RISER})"
        elif not NOTE.match(n):
            return f"'{tok}': '{n}' is not a note (C0 to B8, sharps only)"
    return inst, names, int(tail), loud


def echo_problems(cfg: object, where: str) -> list[str]:
    if not isinstance(cfg, dict):
        return [f"{where}: echo must be an object with delay, fb, mix and tone"]
    out = [f"{where}: echo has no '{k}'" for k in ECHO_LIMITS if k not in cfg]
    for k, (lo, hi) in ECHO_LIMITS.items():
        if k in cfg and not (isinstance(cfg[k], (int, float)) and lo <= cfg[k] <= hi):
            out.append(f"{where}: echo {k} must be from {lo:g} to {hi:g}")
    return out


def song_problems(song: dict, name: str | None = None) -> list[str]:
    """What is wrong with a song, as sentences; [] when it is sound."""
    out = []
    if song.get("version") != 1:
        out.append("version must be 1")
    if not isinstance(song.get("id"), str) or not song.get("id"):
        out.append("the song has no id")
    elif name is not None and song["id"] != name:
        out.append(f"the id '{song['id']}' is not the file's name '{name}'")
    tempo = [k for k in ("bpm", "step") if k in song]
    if len(tempo) != 1:
        out.append("give exactly one of bpm and step")
    elif not (isinstance(song[tempo[0]], (int, float)) and song[tempo[0]] > 0):
        out.append(f"{tempo[0]} must be a number above 0")
    if not isinstance(song.get("loop"), bool):
        out.append("loop must be true or false")
    if "echo" in song:
        out += echo_problems(song["echo"], "the song")
    if song.get("chain", "legacy") not in CHAINS:
        out.append("chain must be 'legacy' (the browser game's output chain) or 'clean'")
    if "swing" in song and not (isinstance(song["swing"], (int, float)) and 0 <= song["swing"] <= 0.5):
        out.append("swing must be from 0 to 0.5 (of a step)")
    tracks = song.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        return out + ["the song has no tracks"]
    totals = []
    for i, tr in enumerate(tracks):
        where = f"track {i + 1} ({tr.get('inst', '?')})"
        for k in sorted(set(tr) - TRACK_KEYS):
            out.append(f"{where}: unknown field '{k}'")
        kit = KITS.get(tr.get("inst"), False)
        if not kit and tr.get("inst") not in ALL_NAMES:
            out.append(f"{where}: no such instrument")
        for key in ("duck", "verb"):
            if key in tr and not (isinstance(tr[key], (int, float)) and 0 <= tr[key] <= 1):
                out.append(f"{where}: {key} must be from 0 to 1")
        if "name" in tr and not (isinstance(tr["name"], str) and re.fullmatch(r"[a-z][a-z0-9_]*", tr["name"])):
            out.append(f"{where}: name (what the track is called on a mixing page) is small letters, digits and underscores")
        if "pitch" in tr and not (kit and isinstance(tr["pitch"], (int, float)) and -12 <= tr["pitch"] <= 12):
            out.append(f"{where}: pitch (semitones, -12 to 12) is for kit tracks: it plays the drums slower and lower, or faster and higher")
        if "drive" in tr and not (isinstance(tr["drive"], (int, float)) and 0 < tr["drive"] <= 10):
            out.append(f"{where}: drive must be above 0 and at most 10")
        if not isinstance(tr.get("notes"), list) or not all(isinstance(s, str) for s in tr.get("notes", [])):
            out.append(f"{where}: notes must be a list of strings")
            continue
        total = 0
        for tok in tokens(tr):
            parsed = parse_token(tok, kit)
            if isinstance(parsed, str):
                out.append(f"{where}: {parsed}")
            else:
                total += parsed[2]
        totals.append(total)
        if total == 0:
            out.append(f"{where}: no notes")
    if song.get("loop") is True and len(set(totals)) > 1:
        out.append(f"a looping song's tracks must all be the same length; these are {totals} steps")
    return out


def load_song(path: Path) -> dict:
    song = json.loads(Path(path).read_text(encoding="utf-8"))
    bad = song_problems(song, Path(path).stem)
    if bad:
        raise ValueError(f"{Path(path).name}: " + "; ".join(bad))
    return song


def step_of(song: dict) -> float:
    return song["step"] if "step" in song else 15 / song["bpm"]


def song_steps(song: dict) -> int:
    return max(sum(int(t.split(":")[1]) for t in tokens(tr)) for tr in song["tracks"])


def song_voices(song: dict, offset: float = 0.0) -> list[dict]:
    """Every voice of one pass of the song: instrument, pitch, seconds held, start in seconds, and its options
    and track settings. `offset` is silence before the first note."""
    step = step_of(song)
    swing = song.get("swing", 0.0) * step
    out = []
    for index, tr in enumerate(song["tracks"]):
        kit = KITS.get(tr["inst"], False)
        gate = tr.get("gate") or DEFAULT_GATE
        speed = 2 ** (tr.get("pitch", 0) / 12)          # a kit track's drums, played slower (and so lower) or faster
        base = {"track": index, "track_vol": tr.get("vol", DEFAULT_TRACK_VOL), "track_pan": tr.get("pan", 0.0),
                "track_echo": tr.get("echo", 0.0), "track_verb": tr.get("verb", 0.0), "duck": tr.get("duck", 0.0)}
        time = offset
        at_step = 0
        for tok in tokens(tr):
            borrowed, names, steps, loud = parse_token(tok, kit)
            dur = steps * step
            t = time + (swing if at_step % 2 else 0.0)      # swing: every second step comes late
            for n in names:
                if not kit or borrowed:
                    out.append({**base, "inst": borrowed or tr["inst"], "hz": freq_of(n), "dur": dur * gate, "t": t,
                                "vol": loud / math.sqrt(len(names)), "bend": tr.get("bend"), "bend_t": tr.get("bend_t"),
                                "vib": tr.get("vib", 0.0)})
                elif n == RISER:
                    out.append({**base, "inst": "noise", "hz": 300.0, "dur": dur, "t": t, "vol": 0.35 * loud, "slide": 3000.0, "swell": True})
                else:
                    sample, vol, rate, pan = kit[n]
                    inst = resolve(sample, 440.0)
                    out.append({**base, "inst": sample, "hz": inst.f0 * rate * speed, "dur": inst.dur / speed, "t": t,
                                "vol": vol * loud, "pan": pan, "kick": n == "K"})
            time += dur
            at_step += steps
    return out


def add_voices(mix: engine.Mix, voices: list[dict], song: bool, drives: dict[int, float] | None = None,
               ducking: np.ndarray | None = None) -> None:
    """Adds voices to the mix. `drives` is track number: saturation amount; such a track's voices are first
    summed on a bus of their own, saturated, and then given the track's volume, pan and echo send. `ducking` is
    the kick's curve (engine.duck_curve): a voice of a track with `duck` is pushed down by it."""
    buses: dict[int, np.ndarray] = {}
    for v in voices:
        if song and drives and v["track"] in drives:
            if v["track"] not in buses:
                buses[v["track"]] = np.zeros_like(mix.dry)
                buses[-v["track"] - 1] = np.array([v["track_vol"], v["track_pan"], v["track_echo"]])
            bus = buses[v["track"]]
            y, start = engine.voice(resolve(v["inst"], v["hz"]), v["hz"], v["dur"], v["t"] * engine.SR, v.get("vol", 1.0), v.get("bend"),
                                    v.get("bend_t"), v.get("slide"), v.get("vib", 0.0), bool(v.get("swell")), v.get("env"))
            end = min(start + len(y), bus.shape[1])
            left, right = engine.pan_gains(v.get("pan", 0.0))
            bus[0, start:end] += y[:end - start] * left
            bus[1, start:end] += y[:end - start] * right
            continue
        y, start = engine.voice(resolve(v["inst"], v["hz"]), v["hz"], v["dur"], (v["t"] + v.get("delay", 0.0)) * engine.SR, v.get("vol", 1.0), v.get("bend"), v.get("bend_t"),
                         v.get("slide"), v.get("vib", 0.0), bool(v.get("swell")), v.get("env"))
        if song:
            if ducking is not None and v.get("duck"):
                end = min(len(ducking), start + len(y))
                y = y[:end - start] * (1 - v["duck"] * ducking[start:end])
            gains = engine.pan_gains(v.get("pan", 0.0), v["track_pan"])
            mix.add(y, start, gains, v["track_vol"] * engine.SONG_BUS, v["track_vol"] * v["track_echo"] * engine.SONG_BUS,
                    v["track_vol"] * v.get("track_verb", 0.0) * engine.SONG_BUS)
        else:
            mix.add(y, start, engine.pan_gains(v.get("pan", 0.0)), engine.SFX_BUS, v.get("echo", 0.0))
    for track, amount in (drives or {}).items():
        if track in buses:
            vol, pan, send = buses[-track - 1]
            wet = engine.pan_bus(engine.drive(buses[track], amount), pan) * (vol * engine.SONG_BUS)
            mix.dry += wet
            if send:
                mix.send += wet * send


def voices_end(voices: list[dict]) -> float:
    """Seconds until the last voice has finished its release."""
    end = 0.0
    for v in voices:
        rel = 0.03 if v.get("swell") else {**resolve(v["inst"], v["hz"]).env, **(v.get("env") or {})}["r"]
        end = max(end, v["t"] + v.get("delay", 0.0) + v["dur"] + rel)
    return end


def trim(x: np.ndarray) -> np.ndarray:
    """Cuts the silence off the end: the file ends 20 ms after it last rises above -70 dB, with a 5 ms fade."""
    loud = np.nonzero(np.abs(x).max(axis=0) > 10 ** (SILENCE_DB / 20))[0]
    if not len(loud):
        return x[:, :engine.QUANTUM]
    end = min(x.shape[1], int(loud[-1]) + int(0.02 * engine.SR))
    out = x[:, :end].copy()
    fade = min(end, int(0.005 * engine.SR))
    out[:, end - fade:] *= np.linspace(1, 0, fade)
    return out


def render_song(song: dict, once: bool = False, keep_tail: bool = False, offset: float = 0.0) -> np.ndarray:
    """A song as stereo samples at 48 kHz. A looping song is one seamless loop unless `once`; a one-shot (or
    `once`) is a single pass from silence, its silent end cut off unless `keep_tail`. `offset` (single pass
    only) is silence before the first note."""
    cfg = {**engine.DEFAULT_ECHO, **song.get("echo", {})}
    looped = song["loop"] and not once
    voices = song_voices(song, 0.0 if looped else offset)
    length = song_steps(song) * step_of(song) + (0.0 if looped else offset)
    tail = engine.echo_tail(cfg) + 0.1 + (engine.HALL_SECONDS if song.get("chain") == "clean" else 0.0)
    mix = engine.Mix(int(math.ceil((max(length, voices_end(voices)) + tail) * engine.SR)))
    clean = song.get("chain") == "clean"
    frames = int(round(length * engine.SR))
    ducking = None
    if any(v.get("duck") for v in voices):
        kicks = [v["t"] for v in voices if v.get("kick")]
        ducking = engine.duck_curve(mix.dry.shape[1], kicks + ([k + length for k in kicks] if looped else []))
        if looped:           # a kick near the loop's end still ducks the start
            tail = ducking[frames:]
            ducking[:min(len(tail), frames)] = np.maximum(ducking[:min(len(tail), frames)], tail[:frames])
    add_voices(mix, voices, True, {i: tr["drive"] for i, tr in enumerate(song["tracks"]) if tr.get("drive")}, ducking)
    if clean:
        out = engine.chain_clean(mix.dry, mix.send, mix.verb, cfg, frames if looped else None)
        peak = float(np.abs(out).max())
        out = out * (0.95 / peak) if peak > 0.95 else out      # never clip: turn the whole song down instead
        return out if looped or keep_tail else trim(out)
    if looped:
        return engine.chain_loop(mix.dry, mix.send, frames, cfg)
    out = engine.chain(mix.dry, mix.send, cfg)
    return out if keep_tail else trim(out)


def render_intro_loop(song: dict) -> tuple[np.ndarray, float]:
    """A looping song as the game plays it: a first pass that starts from silence, then the seamless loop, in one
    array, and the second at which the loop starts (Godot's loop offset). The loop alone begins with the echo
    and reverb of its own end, so played from its first sample it starts with a click and with the end's tail;
    the first pass has neither, and runs into the loop without a join because it ends as the loop does."""
    loop = render_song(song)
    first = render_song(song, once=True, keep_tail=True)[:, :loop.shape[1]]
    return np.concatenate([first, loop], axis=1), loop.shape[1] / engine.SR


def render_stems(song: dict) -> tuple[list[str], list[np.ndarray]]:
    """A looping clean-chain song as one seamless loop a track: (names, stereo arrays). The stems add up to the
    song (the chain is linear and the bass ducks under the whole song's kicks, not its own stem's); all are
    scaled together so that their sum peaks at 0.9 at most."""
    if not (song["loop"] and song.get("chain") == "clean"):
        raise ValueError("stems are for looping songs on the clean chain")
    cfg = {**engine.DEFAULT_ECHO, **song.get("echo", {})}
    voices = song_voices(song)
    length = song_steps(song) * step_of(song)
    frames = int(round(length * engine.SR))
    size = int(math.ceil((max(length, voices_end(voices)) + engine.echo_tail(cfg) + 0.1 + engine.HALL_SECONDS) * engine.SR))
    kicks = [v["t"] for v in voices if v.get("kick")]
    ducking = engine.duck_curve(size, kicks + [k + length for k in kicks])
    tail = ducking[frames:]
    ducking[:min(len(tail), frames)] = np.maximum(ducking[:min(len(tail), frames)], tail[:frames])
    names, stems = [], []
    for index, tr in enumerate(song["tracks"]):
        mix = engine.Mix(size)
        add_voices(mix, [v for v in voices if v["track"] == index], True, None, ducking)
        stems.append(engine.chain_clean(mix.dry, mix.send, mix.verb, cfg, frames))
        names.append(tr.get("name") or f"{tr['inst']}_{index + 1}")
    peak = float(np.abs(sum(stems)).max())
    scale = 0.9 / peak if peak > 0.9 else 1.0
    return names, [s * scale for s in stems]


# ---- sound effects -----------------------------------------------------------------------------------------------
def sfx_problems(doc: dict) -> list[str]:
    out = []
    if doc.get("version") != 1:
        out.append("version must be 1")
    out += echo_problems(doc.get("echo"), "sfx.json")
    table = doc.get("sfx")
    if not isinstance(table, dict) or not table:
        return out + ["sfx must be an object of name: effect"]
    for name, fx in table.items():
        if not re.fullmatch(r"[a-z][A-Za-z0-9_]*", name):
            out.append(f"{name}: a name is letters, digits and underscores, starting with a small letter")
        voices = fx.get("voices") if isinstance(fx, dict) else None
        if not isinstance(voices, list) or not voices:
            out.append(f"{name}: no voices")
            continue
        variants = fx.get("variants", 1)
        if not (isinstance(variants, int) and 1 <= variants <= 16):
            out.append(f"{name}: variants must be a whole number from 1 to 16")
        ranged = False
        for i, v in enumerate(voices):
            where = f"{name} voice {i + 1}"
            for k in sorted(set(v) - VOICE_KEYS):
                out.append(f"{where}: unknown field '{k}'")
            if v.get("inst") not in instruments.NAMES:
                out.append(f"{where}: no such instrument")
            hz = v.get("hz")
            if isinstance(hz, list):
                ranged = True
                if not (len(hz) == 2 and all(isinstance(h, (int, float)) and h > 0 for h in hz) and hz[0] < hz[1]):
                    out.append(f"{where}: a pitch range is [low, high] in Hz")
            elif not (isinstance(hz, (int, float)) and hz > 0):
                out.append(f"{where}: hz must be a number above 0, or [low, high]")
            if not (isinstance(v.get("dur"), (int, float)) and v["dur"] > 0):
                out.append(f"{where}: dur must be a number above 0")
            for k in sorted(set(v.get("env", {})) - set(instruments.DEFAULT_ENV)):
                out.append(f"{where}: env has no '{k}' (a, d, s, sr, r)")
        if variants > 1 and not ranged:
            out.append(f"{name}: variants without a pitch range would all be the same")
    return out


def load_sfx(path: Path = SFX_FILE) -> dict:
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    bad = sfx_problems(doc)
    if bad:
        raise ValueError(f"{Path(path).name}: " + "; ".join(bad))
    return doc


def sfx_voices(doc: dict, name: str, variant: int = 0) -> list[dict]:
    """The voices of one effect, with any random pitch drawn: a seed made from the effect's name, one draw per
    ranged voice per variant, so variant N is always the same."""
    rng = instruments.Rng(zlib.crc32(name.encode("utf-8")) or 1)
    out: list[dict] = []
    for _ in range(variant + 1):
        out = []
        for v in doc["sfx"][name]["voices"]:
            hz = v["hz"]
            if isinstance(hz, list):
                hz = hz[0] + rng.random() * (hz[1] - hz[0])
            out.append({**v, "hz": float(hz), "t": 0.0})
    return out


def render_sfx(doc: dict, name: str, variant: int = 0, keep_tail: bool = False, echo_cfg: dict | None = None) -> np.ndarray:
    """One effect as stereo samples at 48 kHz, through the file's echo."""
    cfg = {**engine.DEFAULT_ECHO, **(echo_cfg or doc["echo"])}
    voices = sfx_voices(doc, name, variant)
    wet = any(v.get("echo") for v in voices)
    mix = engine.Mix(int(math.ceil((voices_end(voices) + (engine.echo_tail(cfg) if wet else 0) + 0.1) * engine.SR)))
    add_voices(mix, voices, False)
    out = engine.chain(mix.dry, mix.send, cfg)
    return out if keep_tail else trim(out)


def sfx_files(doc: dict, name: str) -> list[tuple[str, int]]:
    """(file stem, variant) for each file an effect makes: `beam_1`, `beam_2`... or just the name."""
    n = doc["sfx"][name].get("variants", 1)
    return [(name, 0)] if n == 1 else [(f"{name}_{i + 1}", i) for i in range(n)]


# ---- files -------------------------------------------------------------------------------------------------------
def pcm16(x: np.ndarray) -> np.ndarray:
    """Stereo floats to 16-bit samples, frames by channels."""
    return np.round(np.clip(x.T, -1, 1) * 32767).astype("<i2")


def write_wav(x: np.ndarray, path: Path, mono_if_same: bool = True) -> None:
    pcm = pcm16(x)
    if mono_if_same and np.array_equal(pcm[:, 0], pcm[:, 1]):
        pcm = pcm[:, :1]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(pcm.shape[1])
        w.setsampwidth(2)
        w.setframerate(engine.SR)
        w.writeframes(pcm.tobytes())


def read_wav(path: Path) -> tuple[np.ndarray, int]:
    """A 16-bit WAV as (channels by frames floats, rate)."""
    with wave.open(str(path), "rb") as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").reshape(-1, w.getnchannels())
        return data.T.astype(np.float64) / 32767, w.getframerate()


def write_ogg(x: np.ndarray, path: Path, quality: int = 5) -> None:
    """Ogg Vorbis through ffmpeg, with nothing in the file that changes from run to run."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(engine.SR), "-ac", "2", "-i", "-",
                    "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact",
                    "-c:a", "libvorbis", "-q:a", str(quality), str(path)], input=pcm16(x).tobytes(), check=True)


def write(x: np.ndarray, path: Path) -> None:
    write_ogg(x, path) if Path(path).suffix.lower() == ".ogg" else write_wav(x, path, mono_if_same=False)


def data_problems() -> list[str]:
    """Every problem in the data files under data/audio/."""
    out = []
    if SFX_FILE.is_file():
        try:
            out += [f"sfx.json: {p}" for p in sfx_problems(json.loads(SFX_FILE.read_text(encoding="utf-8")))]
        except json.JSONDecodeError as e:
            out.append(f"sfx.json: {e}")
    for path in sorted(SONG_DIR.glob("*.json")) if SONG_DIR.is_dir() else []:
        try:
            out += [f"{path.name}: {p}" for p in song_problems(json.loads(path.read_text(encoding="utf-8")), path.stem)]
        except json.JSONDecodeError as e:
            out.append(f"{path.name}: {e}")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Render songs and sound effects.")
    sub = ap.add_subparsers(dest="what", required=True)
    s = sub.add_parser("song")
    s.add_argument("file", type=Path)
    s.add_argument("-o", "--out", type=Path)
    s.add_argument("--once", action="store_true", help="a single pass from silence, with its tail")
    f = sub.add_parser("sfx")
    f.add_argument("name", nargs="?")
    f.add_argument("--all", action="store_true")
    f.add_argument("-o", "--out", type=Path, default=OUT / "sfx")
    sub.add_parser("check")
    a = ap.parse_args(argv)
    try:
        if a.what == "check":
            bad = data_problems()
            for line in bad:
                print("PROBLEM: " + line)
            print("audio data OK" if not bad else f"{len(bad)} problems")
            return 1 if bad else 0
        if a.what == "song":
            song = load_song(a.file)
            x = render_song(song, a.once)
            target = a.out or OUT / "songs" / f"{song['id']}.ogg"
            write(x, target)
            print(f"{target} ({x.shape[1] / engine.SR:.2f} s{', one seamless loop' if song['loop'] and not a.once else ''})")
            return 0
        doc = load_sfx()
        names = sorted(doc["sfx"]) if a.all else [a.name]
        if not a.all and a.name not in doc["sfx"]:
            print(f"No effect named {a.name}. There are: {', '.join(sorted(doc['sfx']))}")
            return 1
        for name in names:
            for stem, variant in sfx_files(doc, name):
                x = render_sfx(doc, name, variant)
                write_wav(x, a.out / f"{stem}.wav")
                print(f"{a.out / (stem + '.wav')} ({x.shape[1] / engine.SR:.2f} s)")
        return 0
    except (ValueError, OSError) as e:
        print(f"Cannot render: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
