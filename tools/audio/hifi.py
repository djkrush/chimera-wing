"""The clean instruments: recordings of real instruments and undistorted synthesis, at 48 kHz, for the game's
new music. Nothing here imitates the browser game's sound (that is tools/audio/instruments.py).

  python tools/audio/hifi.py                 list the instruments and where each comes from
  python tools/audio/hifi.py --fetch         download every recording the instruments use into tools/out/vcsl/
  python tools/audio/hifi.py --audition      write tools/review/pages/phase-b-instruments.json, the page on which
                                             the owner hears each candidate and approves the ones songs may use
  python tools/audio/hifi.py --keep          copy the recordings of the approved (and waiting) instruments into
                                             tools/audio/samples/, cut to the part that is used

Why: the owner's verdict on the first new takes (2026-12-03, docs/decisions.md): the bass was distorted, the
drums were poor and thin, the melody's instrument was not acceptable, and "I am not trying to reproduce the
sound quality of the original game". He pointed at The Last Shogunate for how quality instruments were found.
What that game did, and what is done here in our own code: real drums, pianos and mallets come from VCSL, the
Versilian Community Sample Library (https://github.com/sgossner/VCSL), which its makers placed in the public
domain (CC0); basses, leads and pads are synthesized cleanly, with no drive and no clipping.

A recording is downloaded once (tools/out/vcsl/, not in git). Recordings the owner approves are then kept in
the repository under tools/audio/samples/ (mono, 48 kHz, 16-bit FLAC, only the seconds an instrument uses) so a
render never needs the network; that folder is looked in first. APPROVED is his list (docs/decisions.md):
tools/audio/compose.py refuses a song that uses anything else.
An instrument is a list of zones (one sample per pitch region); `get(name).pick(hz)` gives the zone for a note.
"""
import argparse
import json
import math
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from instruments import Inst, Rng

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "tools/out/vcsl"
KEPT = Path(__file__).resolve().parent / "samples"
VCSL = "https://raw.githubusercontent.com/sgossner/VCSL/master/"
SR = 48000
TAU = math.pi * 2
DRUMS = "Membranophones/Struck Membranophones/"
STRUCK = "Idiophones/Struck Idiophones/"
PIANO = "Chordophones/Zithers/Grand Piano, Steinway B/NoSus/JHPiano_NoSus_Close_{}_vl3_rr1.wav"
C = {n: 440 * 2 ** ((12 * (n + 1) - 69) / 12) for n in range(8)}      # the pitch of each C


class Zones:
    """An instrument as samples by pitch region."""

    def __init__(self, zones: list[Inst], about: str) -> None:
        self.zones = zones
        self.about = about

    def pick(self, hz: float) -> Inst:
        return min(self.zones, key=lambda z: abs(math.log2(hz / z.f0)))


# ---- recordings ------------------------------------------------------------------------------------------------
KEEP_SECONDS = 3.1          # no instrument uses more of a recording than this
USES: dict[str, set[str]] = {}       # instrument: the recordings it was built from
_building: list[str] = []


def kept(path: str) -> Path:
    return (KEPT / path).with_suffix(".flac")


def local(path: str) -> Path:
    """Where a recording is on disk: the repository's kept copy if there is one, else the download cache."""
    return kept(path) if kept(path).is_file() else CACHE / path


def fetch(path: str) -> Path:
    if _building:
        USES.setdefault(_building[-1], set()).add(path)
    target = local(path)
    if not target.is_file():
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            urllib.request.urlretrieve(VCSL + urllib.parse.quote(path), target)
        except OSError as e:
            raise RuntimeError(f"could not download the recording {path}: {e}") from e
    return target


def recording(path: str, seconds: float, start_db: float = -34.0) -> np.ndarray:
    """A recording as mono at 48 kHz: the silence before the sound cut off, at most `seconds` long with a short
    fade at the end, peak 0.9."""
    x = decoded(fetch(path))
    x = x[onset(x, start_db):][:int(seconds * SR)].copy()
    fade = min(len(x), int(0.03 * SR))
    x[len(x) - fade:] *= np.linspace(1, 0, fade)
    return x * (0.9 / (np.abs(x).max() or 1))


def decoded(file: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(file), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float64)


def onset(x: np.ndarray, start_db: float = -34.0) -> int:
    """The sample a recording is used from: 24 before it first comes within start_db of its peak."""
    return max(0, int(np.argmax(np.abs(x) > 10 ** (start_db / 20) * np.abs(x).max())) - 24)


def keep(path: str) -> Path:
    """Writes the used part of a downloaded recording into the repository. The peak is kept inside the part, so
    the onset is found at the same sample again."""
    x = decoded(CACHE / path) if (CACHE / path).is_file() else decoded(fetch(path))
    part = x[onset(x):][:int(KEEP_SECONDS * SR)]
    part = part * (0.98 / (np.abs(part).max() or 1))
    target = kept(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f64le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "flac", "-sample_fmt", "s16",
                    "-bitexact", "-map_metadata", "-1", str(target)], input=part.astype("<f8").tobytes(), check=True)
    return target


def norm(x: np.ndarray, peak: float = 0.9) -> np.ndarray:
    return x * (peak / (np.abs(x).max() or 1))


def hit(path: str, seconds: float, env: dict | None = None) -> list[Inst]:
    return [Inst(recording(path, seconds), 440.0, False, {"a": 0.0005, "r": 0.03, **(env or {})}, SR)]


def keys(pattern: str, notes: dict[str, float], seconds: float, env: dict) -> list[Inst]:
    """One recording per zone; `notes` is the name in the file: its pitch in Hz."""
    return [Inst(recording(pattern.format(n), seconds), hz, False, env, SR) for n, hz in notes.items()]


def one_shot(x: np.ndarray) -> Inst:
    x = x.copy()
    fade = min(len(x), 480)
    x[-fade:] *= np.linspace(1, 0, fade)
    return Inst(norm(x), 440.0, False, {"a": 0.0005, "r": 0.03}, SR)


def band(x: np.ndarray, lo: float, hi: float) -> np.ndarray:
    """A band of a sound, cut in the spectrum (so it is exact and the same every time)."""
    spec = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(spec / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6), len(x))


def noise_hit(rng: Rng, seconds: float, lo: float, hi: float, decay: float) -> np.ndarray:
    n = int(seconds * SR)
    t = np.arange(n) / SR
    return norm(band(rng.white(n), lo, hi) * np.exp(-t / decay) * np.minimum(1, t / 0.0005))


def sweep_kick(seconds: float, f_end: float, f_add: float, sweep: float, decay: float) -> np.ndarray:
    t = np.arange(int(seconds * SR)) / SR
    return norm(np.sin(TAU * np.cumsum(f_end + f_add * np.exp(-t / sweep)) / SR) * np.exp(-t / decay) * np.minimum(1, t / 0.001))


def padded(x: np.ndarray, n: int) -> np.ndarray:
    return np.concatenate([x, np.zeros(max(0, n - len(x)))])[:n]


SNARE_NS = DRUMS + "Snare Drum, Modern 1/Snare2_HitNS_v5_rr1_Mid.wav"
SNARE_3M = DRUMS + "Snare Drum, Modern 2/Snare3M_HitNS_v5_rr1_Mid.wav"
BASS_DRUM = DRUMS + "Bass Drum 1/BDrumNew_hit_v5_rr1_Sum.wav"
HAT_CLOSED = STRUCK + "Hi-Hat Cymbal/HiHat_HitC_v2_rr1_Mid.wav"
HAT_OPEN = STRUCK + "Hi-Hat Cymbal/HiHat_HitO_rr1_Mid.wav"
KIT_PARTS = {
    "kick_boom": "a kit bass drum recording over a synthesized boom, gently saturated (the boom-bap kick)",
    "snare_boom": "a snare recording with a synthesized body and a noise crack, gently saturated",
    "hat_boom": "recording: a closed hat, a little shorter",
    "kick_dust": "the boom-bap kick darker: its top rolled off",
    "snare_dust": "the boom-bap snare darker and dustier",
    "hat_dust": "the hat darker and dustier",
    "kick_house": "synthesized: a tight punchy drum-machine kick with a click",
    "clap_house": "three noise bursts and a tail over a hand-clap recording",
    "hat_house": "a hat recording, its low part cut, with a noise tick on top",
    "ohat_house": "an open-hat recording, its low part cut, shortened",
    "kick_techno": "synthesized: a long heavy kick",
    "clap_techno": "the layered clap with a longer, wider tail",
    "hat_metal": "synthesized: a metallic drum-machine hat (six square tones), very short",
    "ohat_metal": "synthesized: the metallic hat left to ring",
    "kick_dnb": "a short punchy kick: a fast sweep, the recording and a click",
    "snare_dnb": "a snare recording tuned up a fourth with a noise crack: the ringing snare of a break",
    "hat_dnb": "recording: a closed hat cut very short",
}


def kit_part(name: str, rng: Rng) -> np.ndarray:
    exp, tanh = np.exp, np.tanh
    if name in ("kick_boom", "kick_dust"):
        n = int(0.6 * SR)
        x = tanh(1.8 * (sweep_kick(0.6, 46, 90, 0.035, 0.22) + 0.7 * padded(recording(BASS_DRUM, 0.6), n)))
        return x if name == "kick_boom" else band(tanh(1.4 * x), 1, 3200)
    if name in ("snare_boom", "snare_dust"):
        sn = recording(SNARE_NS, 0.45)
        t = np.arange(len(sn)) / SR
        x = tanh(1.5 * (norm(sn) + 0.5 * np.sin(TAU * 185 * t) * exp(-t / 0.04) + 0.6 * noise_hit(rng, len(sn) / SR, 1800, 9000, 0.09)))
        return x if name == "snare_boom" else band(tanh(1.4 * x), 1, 3200)
    if name in ("hat_boom", "hat_dust"):
        x = recording(HAT_CLOSED, 0.18)
        return x if name == "hat_boom" else band(x, 1, 4500)
    if name == "kick_house":
        return tanh(1.6 * (sweep_kick(0.45, 50, 170, 0.022, 0.2) + 0.5 * padded(noise_hit(rng, 0.05, 1500, 7000, 0.003), int(0.45 * SR))))
    if name == "kick_techno":
        return tanh(1.6 * (sweep_kick(0.6, 44, 150, 0.028, 0.32) + 0.35 * padded(noise_hit(rng, 0.05, 1500, 7000, 0.003), int(0.6 * SR))))
    if name in ("clap_house", "clap_techno"):
        n = int(0.5 * SR)
        x = np.zeros(n)
        for i in range(3):
            burst = noise_hit(rng, 0.02, 900, 7000, 0.004)
            at = int(i * 0.009 * SR)
            x[at:at + len(burst)] += burst
        tail = noise_hit(rng, 0.48, 800, 6000, 0.12 if name == "clap_house" else 0.2)
        x[int(0.018 * SR):int(0.018 * SR) + len(tail)] += 0.8 * tail[:n - int(0.018 * SR)]
        return norm(x) + 0.6 * padded(recording(STRUCK + "Claps/Clap_rr1.wav", 0.5), n)
    if name == "hat_house":
        x = recording(HAT_CLOSED, 0.12)
        return norm(band(x, 3000, 14000)) + 0.6 * padded(noise_hit(rng, 0.1, 8000, 14000, 0.01), len(x))
    if name == "ohat_house":
        x = recording(HAT_OPEN, 0.3)
        return band(x, 3000, 14000) * exp(-np.arange(len(x)) / SR / 0.12)
    if name in ("hat_metal", "ohat_metal"):
        t = np.arange(int(0.4 * SR)) / SR
        metal = band(sum(np.sign(np.sin(TAU * f * t)) for f in (205, 304, 369, 522, 540, 800)), 6000, 14000)
        x = metal * exp(-t / (0.012 if name == "hat_metal" else 0.11))
        return x[:int((0.08 if name == "hat_metal" else 0.4) * SR)]
    if name == "kick_dnb":
        n = int(0.32 * SR)
        t = np.arange(n) / SR
        return tanh(2.0 * (sweep_kick(0.32, 52, 140, 0.018, 0.12) + 0.6 * padded(recording(BASS_DRUM, 0.32), n) * exp(-t / 0.1)
                           + 0.4 * padded(noise_hit(rng, 0.05, 2500, 9000, 0.003), n)))
    if name == "snare_dnb":
        raw = recording(SNARE_3M, 0.5)
        sn = np.interp(np.arange(0, len(raw) - 1, 1.33), np.arange(len(raw)), raw)
        t = np.arange(len(sn)) / SR
        return tanh(1.8 * (norm(sn) + 0.7 * noise_hit(rng, len(sn) / SR, 2500, 11000, 0.06) + 0.5 * np.sin(TAU * 240 * t) * exp(-t / 0.03)))
    if name == "hat_dnb":
        x = recording(HAT_CLOSED, 0.09)
        return x * exp(-np.arange(len(x)) / SR / 0.025)
    raise KeyError(name)


# ---- clean synthesis -----------------------------------------------------------------------------------------------
def partials(f0: float, seconds: float, amp, cut=None, top: float = 16000) -> np.ndarray:
    """A tone drawn harmonic by harmonic (so nothing aliases): `amp(k)` is each harmonic's level and `cut`, if
    given, a low-pass frequency for every sample."""
    t = np.arange(int(round(seconds * SR))) / SR
    d = np.zeros(len(t))
    k = 1
    while f0 * k < top:
        a = amp(k)
        if a:
            level = a if cut is None else a / (1 + (f0 * k / cut) ** 4)
            d += level * np.sin(TAU * f0 * k * t + 0.61 * k * k)
        k += 1
    return d


def looped(f0: int, voices: list[tuple[float, float]], amp, lowpass: float, seconds: float = 1.0) -> np.ndarray:
    """A seamless loop: each voice is (offset in whole Hz, level), so every partial fits the loop exactly."""
    d = np.zeros(int(seconds * SR))
    for off, level in voices:
        d += level * partials(f0 + off, seconds, lambda k: amp(k) / (1 + ((f0 + off) * k / lowpass) ** 4), top=min(16000, lowpass * 3))
    return norm(d)


def sustained(data: np.ndarray, f0: float, env: dict) -> Inst:
    return Inst(data, f0, True, env, SR)


def build(name: str) -> Zones:
    rng = Rng(sum(name.encode()) * 7919 + 1)
    exp = np.exp

    def noise(seconds: float) -> np.ndarray:
        return rng.white(int(seconds * SR))

    # --- kicks
    if name == "kick_real":
        return Zones(hit(DRUMS + "Bass Drum 1/BDrumNew_hit_v7_rr1_Sum.wav", 0.5), "recording: a kit bass drum, hit hard")
    if name == "kick_deep":
        rec = recording(DRUMS + "Bass Drum 1/BDrumNew_hit_v5_rr1_Sum.wav", 0.5)
        t = np.arange(len(rec)) / SR
        thump = np.sin(TAU * np.cumsum(50 + 70 * exp(-t / 0.03)) / SR) * exp(-t / 0.16) * np.minimum(1, t / 0.002)
        both = 0.7 * rec + 0.8 * thump
        both[-1440:] *= np.linspace(1, 0, 1440)
        return Zones([Inst(norm(both), 440.0, False, {"a": 0.0005, "r": 0.03}, SR)],
                     "recording of a kit bass drum over a clean sine thump for weight")
    if name == "kick_synth":
        t = np.arange(int(0.45 * SR)) / SR
        body = np.sin(TAU * np.cumsum(48 + 110 * exp(-t / 0.028)) / SR) * exp(-t / 0.2) * np.minimum(1, t / 0.0015)
        click = np.diff(noise(0.45), prepend=0.0) * exp(-t / 0.002) * 0.15
        both = body + click
        both[-1440:] *= np.linspace(1, 0, 1440)
        return Zones([Inst(norm(both), 440.0, False, {"a": 0.0005, "r": 0.03}, SR)],
                     "synthesized: a clean sine kick in the drum-machine manner, no distortion")
    # --- snares, hats and the rest of a kit
    one_shots = {
        "snare_crisp": (DRUMS + "Snare Drum, Modern 1/Snare2_HitSN_v5_rr1_Mid.wav", 0.5, "recording: a modern snare, snares on"),
        "snare_fat": (DRUMS + "Snare Drum, Modern 3/Snare4_HitSN_v5_rr1_Mid.wav", 0.5, "recording: a deeper snare"),
        "snare_rim": (DRUMS + "Snare Drum, Modern 3/Snare4_rimshot_v2_rr1_Mid.wav", 0.5, "recording: a rimshot, the crack of a breakbeat"),
        "ghost": (DRUMS + "Snare Drum, Modern 1/Snare2_HitSN_v3_rr1_Mid.wav", 0.3, "recording: the same snare played softly"),
        "hh": (STRUCK + "Hi-Hat Cymbal/HiHat_HitC_v3_rr1_Mid.wav", 0.2, "recording: closed hi-hat"),
        "hh_soft": (STRUCK + "Hi-Hat Cymbal/HiHat_HitC_v1_rr1_Mid.wav", 0.2, "recording: closed hi-hat, soft"),
        "hh_open": (STRUCK + "Hi-Hat Cymbal/HiHat_HitO_rr1_Mid.wav", 0.6, "recording: open hi-hat"),
        "cym_crash": (STRUCK + "Suspended Cymbal 1/susCymb1_hit_f1.wav", 2.0, "recording: a cymbal crash"),
        "cym_ride": (STRUCK + "Suspended Cymbal 1/susCymb1_hit_bell_mf1.wav", 0.9, "recording: a cymbal's bell"),
        "handclap": (STRUCK + "Claps/Clap_rr1.wav", 0.4, "recording: a hand clap"),
        "tamb": (STRUCK + "Tambourine 1/Tamb1_Hit_v2_rr1_Mid.wav", 0.35, "recording: tambourine"),
        "shaker": (STRUCK + "Shaker, Small/Mid_ShakerDouble_Down_rr1.wav", 0.25, "recording: shaker"),
        "conga": (DRUMS + "Conga/Conga_HitN_v3_rr1_Sum.wav", 0.5, "recording: conga"),
        "cowbell": (STRUCK + "Cowbells/Cowbell1_Hit_v3_rr1_Mid.wav", 0.4, "recording: cowbell"),
        "tom_real": (DRUMS + "Tom 1/Stick/TomH_HitS_v4_rr1_Mid.wav", 0.6, "recording: a tom"),
    }
    if name in one_shots:
        path, seconds, about = one_shots[name]
        return Zones(hit(path, seconds), about)
    if name == "snare_clap":
        a = recording(DRUMS + "Snare Drum, Modern 1/Snare2_HitSN_v5_rr1_Mid.wav", 0.5)
        b = recording(STRUCK + "Claps/Clap_rr1.wav", 0.5)
        n = min(len(a), len(b))
        return Zones([Inst(norm(a[:n] + 0.6 * b[:n]), 440.0, False, {"a": 0.0005, "r": 0.03}, SR)],
                     "recordings: the crisp snare with a hand clap on top")
    # --- drum-machine hats (approved 2026-12-03) and the dark sweeping chord synth (approved the same day)
    if name in ("hh_edm", "hh_edm_open"):
        seconds, decay, lo = (0.07, 0.014, 7000) if name == "hh_edm" else (0.32, 0.09, 6500)
        return Zones([one_shot(noise_hit(rng, seconds, lo, 15500, decay))],
                     "synthesized: a drum-machine closed hat, very short" if name == "hh_edm" else "synthesized: a drum-machine open hat, short")
    if name == "sweep_soft":
        zones = []
        for f0 in (131, 262):
            t = np.arange(5 * SR) / SR
            d = np.zeros(len(t))
            for off in (-0.9, -0.55, -0.2, 0.0, 0.25, 0.6, 0.95):
                d += partials(f0 * 2 ** (off * 0.012), 5.0, lambda k: 1 / k, 350 + 1900 * (1 - exp(-t / 1.2)), 9000)
            d *= np.minimum(1, t / 0.8)
            d[-4800:] *= np.linspace(1, 0, 4800)
            zones.append(Inst(norm(d), float(f0), False, {"a": 0.05, "r": 0.9}, SR))
        return Zones(zones, "synthesized: a dark sweep that opens after the note starts and stays open")
    # --- the drum kits made the way The Last Shogunate made its kits (the owner, 2026-12-03: they "were actually
    # very good and may translate to this game"): a synthesized body under or in place of a recording, noise
    # shaped into claps and hats, and a gentle soft saturation that glues the layers. New code; its method only.
    if name in KIT_PARTS:
        return Zones([one_shot(kit_part(name, rng))], KIT_PARTS[name])
    # --- basses: clean, nothing driven
    if name == "sub_pure":
        return Zones([sustained(looped(55, [(0, 1)], lambda k: (1, 0.06)[k - 1] if k < 3 else 0, 2000, 0.2), 55, {"a": 0.006, "r": 0.06})],
                     "synthesized: a pure sine sub, the cleanest and deepest")
    if name == "sub_round":
        return Zones([sustained(looped(55, [(0, 1)], lambda k: (1, 0.2, 0.07, 0.02)[k - 1] if k < 5 else 0, 2000, 0.2), 55, {"a": 0.006, "r": 0.06})],
                     "synthesized: a sine with a little harmonic on top so small speakers hear it; not distorted")
    if name in ("bass_pluck", "bass_fm", "bass_square"):
        zones = []
        for f0 in (55, 110):
            n = int(0.8 * SR)
            t = np.arange(n) / SR
            if name == "bass_pluck":
                d = norm(partials(f0, 0.8, lambda k: 1 / k, 240 + 1700 * exp(-t / 0.07), 6000)) * 0.6 + 0.6 * np.sin(TAU * f0 * t)
                about = "synthesized: a saw whose filter closes on each note over a clean sine; a rounded pluck"
            elif name == "bass_fm":
                w = TAU * f0 * t
                d = np.sin(w + (0.4 + 2.6 * exp(-t / 0.07)) * np.sin(w)) * 0.8 + 0.4 * np.sin(w)
                about = "synthesized FM bass in the manner of early-90s house: a hard attack that mellows"
            else:
                d = norm(partials(f0, 0.8, lambda k: 1 / k if k % 2 else 0, 300 + 900 * exp(-t / 0.1), 5000)) * 0.6 + 0.5 * np.sin(TAU * f0 * t)
                about = "synthesized: a hollow square bass, soft and round"
            zones.append(Inst(norm(d * (0.3 + 0.7 * exp(-t / 0.5)) * np.minimum(1, t / 0.002)), float(f0), False, {"a": 0.002, "r": 0.04}, SR))
        return Zones(zones, about)
    # --- keys and mallets
    if name == "grand":
        return Zones(keys(PIANO, {f"C{n}": C[n] for n in (2, 3, 4, 5, 6)}, 3.0, {"a": 0.001, "r": 0.25}),
                     "recording: a Steinway grand piano")
    if name == "piano_fm":
        return Zones(keys("Electrophones/TX81Z/Piano 1/Piano 1_{}_vl2.wav", {f"C{n}": C[n] for n in (2, 3, 4, 5)}, 2.5, {"a": 0.001, "r": 0.2}),
                     "recording: the piano of a Yamaha TX81Z, the synth piano of the era")
    if name == "epiano_fm":
        return Zones(keys("Electrophones/TX81Z/FM Piano/FMPiano_{}_vl2.wav", {f"C{n}": C[n] for n in (2, 3, 4, 5)}, 2.5, {"a": 0.001, "r": 0.25}),
                     "recording: the TX81Z's electric piano, glassy")
    if name == "vibes":
        notes = {"A2": 110.0, "C3": C[3], "B3": 246.94, "A4": 440.0, "C5": C[5]}
        return Zones(keys(STRUCK + "Vibraphone/Hard Mallets/Vibes_hard_{}_v3_rr1_Main.wav", notes, 3.0, {"a": 0.001, "r": 0.3}),
                     "recording: vibraphone")
    if name == "glock":
        notes = {"G4": 392.0, "C5": C[5], "G5": 783.99, "C6": C[6], "G6": 1567.98}
        return Zones(keys(STRUCK + "Glockenspiel/glock_medium_{}_01.wav", notes, 2.5, {"a": 0.001, "r": 0.3}),
                     "recording: glockenspiel, bright bells")
    # --- synth leads, pads and the stab
    if name == "lead_saw":
        zones = [sustained(looped(f0, [(0, 0.55), (2, 0.45)], lambda k: 1 / k, 3400), float(f0), {"a": 0.012, "d": 0.3, "s": 0.8, "r": 0.12})
                 for f0 in (220, 440, 880)]
        return Zones(zones, "synthesized: two saws a little apart, filtered warm; a classic synth lead")
    if name == "lead_soft":
        zones = [sustained(looped(f0, [(0, 0.6), (1, 0.4)], lambda k: 1 / k ** 1.6 if k % 2 else 0.15 / k ** 2, 5000), float(f0),
                           {"a": 0.02, "d": 0.3, "s": 0.85, "r": 0.15}) for f0 in (220, 440, 880)]
        return Zones(zones, "synthesized: a soft, flute-like lead")
    if name == "pad_saw":
        return Zones([sustained(looped(f0, [(o, 1 - abs(o) * 0.15) for o in (-3, -2, -1, 0, 1, 2, 3)], lambda k: 1 / k, 2600), float(f0), {"a": 0.4, "r": 0.8})
                      for f0 in (131, 262)], "synthesized: seven saws spread wide; a string-machine pad")
    if name == "pad_warm":
        return Zones([sustained(looped(f0, [(0, 0.5), (1, 0.5)], lambda k: 1 / k ** 2 if k % 2 else 0.1 / k, 1800), float(f0), {"a": 0.6, "r": 1.0})
                      for f0 in (131, 262)], "synthesized: a dark, soft pad")
    if name in ("stab_major", "stab_minor"):
        third = 4 if name == "stab_major" else 3
        n = int(0.9 * SR)
        t = np.arange(n) / SR
        d = np.zeros(n)
        for semi in (0, third, 7, 12):
            for det in (-0.7, 0.0, 0.8):
                d += partials(C[3] * 2 ** (semi / 12) + det, 0.9, lambda k: 1 / k, 900 + 6000 * exp(-t / 0.08), 12000)
        d *= np.minimum(1, t / 0.002) * (exp(-t / 0.3) + 0.1 * exp(-t / 0.9))
        return Zones([Inst(norm(d), C[3], False, {"a": 0.002, "r": 0.12}, SR)], "synthesized: a sampled rave chord, its filter closing fast; not driven")
    raise KeyError(name)


# What exists, by the job it does in a song. The audition page follows this order.
ROLES = {
    "Kick drum": ["kick_real", "kick_deep", "kick_synth"],
    "Snare drum": ["snare_crisp", "snare_fat", "snare_rim", "snare_clap"],
    "Deep sub bass": ["sub_pure", "sub_round"],
    "Moving bass": ["bass_pluck", "bass_fm", "bass_square"],
    "Melody": ["grand", "piano_fm", "epiano_fm", "vibes", "glock", "lead_saw", "lead_soft"],
    "Chords": ["grand", "piano_fm", "stab_major", "pad_saw", "pad_warm"],
}
EXTRAS = ["ghost", "hh", "hh_soft", "hh_open", "cym_crash", "cym_ride", "handclap", "tamb", "shaker", "conga", "cowbell", "tom_real", "stab_minor",
          "hh_edm", "hh_edm_open", "sweep_soft", *KIT_PARTS]
NAMES = tuple(dict.fromkeys([n for group in ROLES.values() for n in group] + EXTRAS))
assert not set(NAMES) & set(__import__("instruments").NAMES), "a clean instrument shares a name with the first bank"
# Kits: letter: (instrument, volume, rate, pan). K S G H O C Y P T L as in the other kits; M tambourine,
# A shaker, N conga, B cowbell, h a soft hat; the drum-machine sounds: E closed hat, U open hat, Q clap.
PERC = {"G": ("ghost", 0.5, 1.0, 0.0), "H": ("hh", 0.5, 1.0, 0.3), "h": ("hh_soft", 0.45, 1.0, 0.3), "O": ("hh_open", 0.4, 1.0, 0.3),
        "C": ("cym_crash", 0.5, 1.0, -0.35), "Y": ("cym_ride", 0.35, 1.0, 0.35), "P": ("handclap", 0.6, 1.0, -0.15), "T": ("tom_real", 0.7, 1.0, 0.2),
        "L": ("tom_real", 0.7, 0.75, -0.2), "M": ("tamb", 0.4, 1.0, -0.3), "A": ("shaker", 0.4, 1.0, 0.4), "N": ("conga", 0.5, 1.0, -0.25),
        "B": ("cowbell", 0.3, 1.0, 0.25), "E": ("hh_edm", 0.4, 1.0, 0.25), "U": ("hh_edm_open", 0.35, 1.0, 0.25)}
KITS = {f"kit_{k}_{s}": {"K": (f"kick_{k}", 1.0, 1.0, 0.0), "S": (f"snare_{s}", 0.85, 1.0, 0.0), **PERC}
        for k in ("real", "deep", "synth") for s in ("crisp", "fat", "rim", "clap")}
# The kits after The Last Shogunate's: each a whole kit of its own sounds. K kick, S snare or clap, H closed hat,
# O open hat, A shaker (the approved recording).
SHAKER = ("shaker", 0.4, 1.0, 0.4)
KITS.update({
    "kit_boom": {"K": ("kick_boom", 1.0, 1.0, 0.0), "S": ("snare_boom", 0.9, 1.0, 0.0), "H": ("hat_boom", 0.5, 1.0, 0.3), "O": ("hh_open", 0.4, 1.0, 0.3), "A": SHAKER},
    "kit_dust": {"K": ("kick_dust", 1.0, 1.0, 0.0), "S": ("snare_dust", 0.9, 1.0, 0.0), "H": ("hat_dust", 0.55, 1.0, 0.3), "O": ("hh_open", 0.3, 1.0, 0.3), "A": SHAKER},
    "kit_house": {"K": ("kick_house", 1.0, 1.0, 0.0), "S": ("clap_house", 0.8, 1.0, 0.0), "H": ("hat_house", 0.45, 1.0, 0.25), "O": ("ohat_house", 0.45, 1.0, 0.25), "A": SHAKER},
    "kit_techno": {"K": ("kick_techno", 1.0, 1.0, 0.0), "S": ("clap_techno", 0.8, 1.0, 0.0), "H": ("hat_metal", 0.4, 1.0, 0.25), "O": ("ohat_metal", 0.4, 1.0, 0.25), "A": SHAKER},
    "kit_dnb": {"K": ("kick_dnb", 1.0, 1.0, 0.0), "S": ("snare_dnb", 0.9, 1.0, 0.0), "H": ("hat_dnb", 0.5, 1.0, 0.3), "O": ("hh_open", 0.35, 1.0, 0.3), "A": SHAKER},
})

_BUILT: dict[str, Zones] = {}


def get(name: str) -> Zones:
    if name not in _BUILT:
        _building.append(name)
        try:
            _BUILT[name] = build(name)
        finally:
            _building.pop()
    return _BUILT[name]


# The owner's picks on the instrument page, 2026-12-03 (docs/decisions.md, "Approved instruments"), by the job
# he approved each for. A song uses nothing else (compose.unapproved).
APPROVED = {
    "Kick drum": ["kick_real", "kick_deep"],
    "Snare drum": ["snare_crisp", "snare_fat", "snare_clap"],
    "Deep sub bass": ["sub_round"],
    "Moving bass": ["bass_pluck", "bass_fm", "bass_square"],
    # piano_fm was in his first picks; on hearing it carry take C he said it "was definitely not approved": out.
    "Melody": ["grand", "vibes", "glock", "lead_saw", "lead_soft"],
    "Chords": ["grand", "pad_saw", "pad_warm", "sweep_soft"],
    # He heard these only inside "Several together" and the snare card, and said of it "This is the quality I want".
    "Percussion": ["ghost", "hh", "hh_soft", "hh_open", "shaker", "tamb", "conga", "handclap", "hh_edm", "hh_edm_open"],
}
# On trial: offered on the page that is with him now, and used in that page's takes beside their own audition
# cards, so he hears them in a song. Never installed; each moves to APPROVED on his yes or is taken out.
WAITING = list(KIT_PARTS)
OK = frozenset(n for group in APPROVED.values() for n in group)
USABLE = OK | frozenset(WAITING)


def kit_name(kick: str, snare: str) -> str:
    return f"kit_{kick.removeprefix('kick_')}_{snare.removeprefix('snare_')}"


def keep_all() -> list[Path]:
    out = []
    for name in sorted(OK | set(WAITING)):
        get(name)
        out += [keep(path) for path in sorted(USES.get(name, ()))]
    return sorted(set(out))


def sources() -> list[str]:
    """Every recording any instrument uses."""
    for name in NAMES:
        get(name)
    return sorted(p.relative_to(CACHE).as_posix() for p in CACHE.rglob("*.wav")) if CACHE.is_dir() else []


# ---- the audition page -----------------------------------------------------------------------------------------------
def audition_song(song_id: str, tracks: list[dict], bpm: float = 108) -> dict:
    return {"version": 1, "id": song_id, "bpm": bpm, "loop": False, "chain": "clean",
            "echo": {"delay": round(15 / bpm, 4), "fb": 0.3, "mix": 0.25, "tone": 4000}, "tracks": tracks}


BREAK = ["K:1 R:1 h:1:60 R:1 S:1 R:1 H:1 G:1:60 R:1 G:1:50 K:1 R:1 S:1 R:1 H:1 G:1:60",
         "K:1 R:1 h:1:60 K:1 S:1 R:1 H:1 R:1 R:1 G:1:50 K:1 R:1 S:1 R:1 S:1:70 R:1"]
HATS = ["H:1 h:1:50 H:1:70 h:1:50 H:1 h:1:50 H:1:70 h:1:50 H:1 h:1:50 H:1:70 h:1:50 H:1 h:1:50 O:1 R:1"] * 2
LINE = ["A4:3 C5:1 E5:2 A5:4 G5:2 E5:4", "F5:3 C5:1 F5:2 A5:4 G5:2 F5:2 C5:2", "D5:3 B4:1 D5:2 G5:4 F5:2 D5:4", "E5:6 D5:2 B4:8"]
ROLL = ["A1:1 A1:1 A2:1 A1:1 A1:1 A1:1 A2:1 A1:1 A1:1 A2:1 A1:1 A1:1 A1:1 A2:1 A1:1 A2:1",
        "F1:1 A2:1 F1:1 F1:1 F2:1 F1:1 F1:1 F1:1 F2:1 F1:1 F1:1 F2:1 F1:1 F1:1 F2:1 F1:1"]
LONG = ["A1:8 R:2 A1:2 R:2 E1:2", "F1:6 R:2 F1:4 R:2 G1:2"]
CHORDS = ["R:2 A3+C4+E4:1 R:2 A3+C4+E4:1 R:4 A3+C4+E4:1 R:2 A3+C4+E4:1 R:2", "R:2 F3+A3+C4:1 R:2 F3+A3+C4:1 R:4 F3+A3+C4:1 R:2 F3+A3+C4:1 R:2",
          "R:2 G3+B3+D4:1 R:2 G3+B3+D4:1 R:4 G3+B3+D4:1 R:2 G3+B3+D4:1 R:2", "E3+G3+B3:12 R:4"]
PADS = ["A3+C4+E4:16", "F3+A3+C4:16", "G3+B3+D4:16", "E3+G3+B3:16"]


def audition() -> dict:
    """The page description: each candidate alone in a short phrase, grouped by its job."""
    def drums(kit: str) -> list[dict]:
        return [{"inst": kit, "vol": 0.8, "notes": BREAK}, {"inst": kit, "vol": 0.6, "notes": HATS}]

    def takes(role: str) -> list[dict]:
        out = []
        for name in ROLES[role]:
            if role == "Kick drum":
                tracks = [{"inst": f"kit_{name[5:]}_crisp", "vol": 0.8, "notes": ["K:1 R:3 K:1 R:3 K:1 R:1 K:1 R:1 K:1 R:3"] * 2}]
            elif role == "Snare drum":
                tracks = drums(f"kit_deep_{name[6:]}")
            elif role == "Deep sub bass":
                tracks = [{"inst": name, "vol": 0.7, "duck": 0.6, "gate": 0.98, "notes": LONG * 2}, {"inst": "kit_deep_crisp", "vol": 0.8, "notes": BREAK * 2}]
            elif role == "Moving bass":
                tracks = [{"inst": name, "vol": 0.5, "duck": 0.5, "notes": ROLL * 2}, {"inst": "kit_deep_crisp", "vol": 0.8, "notes": BREAK * 2}]
            elif role == "Melody":
                tracks = [{"inst": name, "vol": 0.4, "echo": 0.3, "verb": 0.3, "notes": LINE}]
            else:
                long_notes = name.startswith("pad")
                tracks = [{"inst": name, "vol": 0.3 if long_notes else 0.4, "verb": 0.3, "gate": 1 if long_notes else 0.92,
                           "notes": PADS if long_notes else [c.replace("+C4+E4", "").replace("+A3+C4", "").replace("+B3+D4", "").replace("+G3+B3", "")
                                                              for c in CHORDS] if name.startswith("stab") else CHORDS}]
            out.append({"song_data": audition_song(f"{name}_{role[:3].lower()}", tracks), "normalize": 0.7, "caption": f"{name}: {get(name).about}"})
        return out

    notes = {
        "Kick drum": "Each kick alone. None is driven or clipped.",
        "Snare drum": "Each snare inside the same two-bar break, with real hats and a soft ghost snare, on the deep kick.",
        "Deep sub bass": "Long low notes under the break. The bass dips out of the way of every kick (you asked for that), so the two never fight. Needs headphones or real speakers: these notes are 40 to 55 Hz.",
        "Moving bass": "The rolling line you liked in take B, in three clean sounds, ducking under the kick.",
        "Melody": "The same four bars on each. Pick every one you would accept as a melody instrument; I will only use those.",
        "Chords": "Offbeat chords (piano, stab) or held chords (pads).",
    }
    cards = [{"id": role.split()[0].upper() if role != "Deep sub bass" else "SUB", "heading": role, "text": notes[role], "takes": takes(role),
              "choices": ["I have marked the ones I approve in the notes", "None of these: say what is wrong"]} for role in ROLES]
    full = audition_song("all_together", drums("kit_deep_crisp") + [
        {"inst": "kit_deep_crisp", "vol": 0.45, "notes": ["R:2 A:1 R:1 R:2 A:1 R:1 R:2 A:1 R:1 M:1 R:1 A:1 R:1", "R:2 A:1 R:1 N:1 R:1 A:1 N:1 R:2 A:1 R:1 M:1 R:1 A:1 N:1"]},
        {"inst": "sub_round", "vol": 0.6, "duck": 0.6, "gate": 0.98, "notes": LONG}, {"inst": "bass_pluck", "vol": 0.35, "duck": 0.5, "notes": ROLL},
        {"inst": "grand", "vol": 0.3, "pan": 0.3, "echo": 0.3, "verb": 0.3, "notes": CHORDS[:2]}, {"inst": "pad_saw", "vol": 0.14, "pan": -0.3, "verb": 0.4, "gate": 1, "notes": PADS[:2]},
        {"inst": "lead_saw", "vol": 0.22, "echo": 0.3, "verb": 0.3, "notes": LINE[:2]}])
    for tr in full["tracks"]:
        tr["notes"] = tr["notes"] * 2
    cards.append({"id": "ALL", "heading": "Several together",
                  "text": "Four bars with three drum tracks layered (the break, the hats, and a shaker, tambourine and conga track), the round sub, the plucked bass, grand piano chords, a pad and the saw lead. This is only to hear the instruments side by side, not a song.",
                  "takes": [{"song_data": full, "normalize": 0.8, "caption": "deep kick, crisp snare, layered percussion, sub_round, bass_pluck, grand, pad_saw, lead_saw"}],
                  "choices": ["This is the quality I want", "Better, not there yet", "Still wrong"]})
    return {"title": "Chimera Wing music: choose the instruments",
            "intro": "You said you need to approve the instruments, that the bass and kick were distorted, the drums poor and thin, and the melody instrument not acceptable; and that you are not after the old game's sound quality. So I started the instruments again.\n\nI looked at how The Last Shogunate found its good instruments: its drums and pianos are real recordings from a free public-domain library (VCSL), layered with clean synthesis. I have done the same here in new code. The drums, pianos, vibraphone and glockenspiel below are real recordings. The basses, leads and pads are synthesized with nothing driven or clipped, at full quality (48 kHz, none of the old game's sample crushing or its compressor). There is also a hall reverb now, and the bass ducks under the kick.\n\nI cannot hear, so these are picked by what they are, not by how they sound. In each card's notes box, write the names you approve (for example: kick_deep, snare_rim). Songs will use only approved instruments. If a whole group is wrong, say what you want instead and I will find more.\n\nNothing costs money: the recordings are public domain (CC0).",
            "cards": cards}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="The clean instruments.")
    ap.add_argument("--fetch", action="store_true")
    ap.add_argument("--audition", action="store_true")
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args(argv)
    try:
        if a.keep:
            files = keep_all()
            print(f"{len(files)} recordings, {sum(f.stat().st_size for f in files) / 1e6:.1f} MB, in {KEPT.relative_to(ROOT).as_posix()}/")
            return 0
        if a.audition:
            target = ROOT / "tools/review/pages/phase-b-instruments.json"
            target.write_bytes((json.dumps(audition(), indent=1) + "\n").encode("utf-8"))
            print(target.relative_to(ROOT).as_posix())
            return 0
        for name in NAMES:
            z = get(name)
            state = "approved" if name in OK else "waiting " if name in WAITING else "no      "
            print(f"{name:<13}{state}  {len(z.zones)} zone{'s' if len(z.zones) > 1 else ' '}  {z.about}")
        if a.fetch:
            print(f"{len(sources())} recordings in {CACHE.relative_to(ROOT).as_posix()}/")
        return 0
    except (RuntimeError, subprocess.CalledProcessError) as e:
        print(f"Cannot build the instruments: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
