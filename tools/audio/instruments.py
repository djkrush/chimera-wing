"""The sample bank of the sound tool: the browser game's 27 instruments, built offline.

Each instrument is a short sample synthesized at 32 kHz and passed through a BRR encoder and decoder (the
SNES's 4-bit sample format), exactly as `legacy/js/audio.js` builds them when its page starts. `build()` follows
that file's `buildSamples()` line by line and in the same order, so it draws random numbers in the same order;
with the same seeded source in the browser (tools/audio/legacy_capture.py) the two banks can be compared sample
by sample. The plan is docs/designs/phase-b.md (sections 2.1, 2.2 and 2.6).

  python tools/audio/instruments.py            list the bank (name, pitch, loop, seconds, envelope)

`bank()` is what the other tools call: the whole bank, built once and cached under tools/out/audio/ by a hash
of this file. Set CHIMERA_AUDIO_NOCACHE=1 to build it afresh.
"""
import hashlib
import math
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
CACHE_DIR = ROOT / "tools/out/audio"
SR = 32000            # the bank's sample rate, the SNES's
SEED = 1992           # the bank's random seed (the year of the two Acen records)
TAU = math.pi * 2
MASK = 0xFFFFFFFF
DEFAULT_ENV = {"a": 0.002, "d": 0.0, "s": 1.0, "sr": 0.0, "r": 0.03}
LEGACY = ("sq12", "sq25", "sq50", "saw", "sine", "noise", "lead", "brass", "strings", "choir", "hoover", "reese",
          "sub", "organ", "piano", "epiano", "bell", "orch", "timp", "kick", "snare", "hat", "ohat", "crash", "ride",
          "clap", "boom")
# The second group is ours, not the browser game's: made after the study of the owner's reference songs
# (docs/research/acen-study.md), for the bass and the breakbeat the old bank could not give.
RAVE = ("subdeep", "bassroll", "stabmaj", "stabmin", "bkick", "bsnare", "bhat", "bohat", "tom", "pianobright")
RAVE_SEED = 1993
NAMES = LEGACY + RAVE


class Rng:
    """xorshift32 (shifts 13, 17, 5), the algorithm of the game's play source, as a source of its own for sound.
    Seed 1 gives 270369, 67634689, 2647435461."""

    def __init__(self, seed: int = 1) -> None:
        self.state = (seed & MASK) or 1

    def next(self) -> int:
        s = self.state
        s ^= (s << 13) & MASK
        s ^= s >> 17
        s ^= (s << 5) & MASK
        self.state = s
        return s

    def random(self) -> float:
        """The next number in [0, 1), standing in for the browser's Math.random."""
        return self.next() / 4294967296.0

    def white(self, n: int) -> np.ndarray:
        """n samples of uniform noise in [-1, 1)."""
        s = self.state
        out = [0.0] * n
        for i in range(n):
            s ^= (s << 13) & MASK
            s ^= s >> 17
            s ^= (s << 5) & MASK
            out[i] = s / 2147483648.0 - 1.0
        self.state = s
        return np.array(out)


class Inst:
    """One instrument: the decoded sample, the pitch it plays at rate 1, whether it loops, and its envelope."""

    def __init__(self, data: np.ndarray, f0: float, loop: bool, env: dict, sr: int = SR) -> None:
        self.data = data
        self.f0 = f0
        self.loop = loop
        self.env = {**DEFAULT_ENV, **env}
        self.sr = sr                      # the sample's own rate: 32 kHz for the bank here, 48 kHz for the clean set
        self.dur = len(data) / sr


# ---- synthesis helpers (audio.js lines 13 to 68) -------------------------------------------------------------
def js_round(x: float) -> int:
    """JavaScript's Math.round: halves go up."""
    return math.floor(x + 0.5)


def length(seconds: float) -> int:
    """Seconds to samples, a whole number of 16-sample BRR blocks."""
    return js_round(seconds * SR / 16) * 16


def buf(seconds: float) -> np.ndarray:
    return np.zeros(length(seconds))


def cycle(amps: list[float]) -> np.ndarray:
    """One 2048-point cycle from harmonic amplitudes, with a wrap point at the end."""
    n = 2048
    i = np.arange(n)
    t = np.zeros(n + 1)
    for k, a in enumerate(amps):
        if a:
            t[:n] += a * np.sin(TAU * (k + 1) * i / n)
    t[n] = t[0]
    return t


SINE = cycle([1.0])


def saw(n: int, roll: float = 1.0) -> list[float]:
    return [1 / (k + 1) ** roll for k in range(n)]


def pulse(duty: float, n: int) -> list[float]:
    return [math.sin(math.pi * (k + 1) * duty) / (k + 1) for k in range(n)]


def add_osc(d: np.ndarray, tab: np.ndarray, hz: float, vol: float, vib: float = 0.0, ph: float = 0.0) -> np.ndarray:
    """Adds a table oscillator, read with straight-line interpolation; `vib` wobbles its rate at 5 Hz."""
    n = len(d)
    inc = hz * 2048 / SR
    steps = inc * (1 + vib * np.sin(TAU * 5 * np.arange(n) / SR)) if vib else np.full(n, inc)
    phase = (ph + np.concatenate([[0.0], np.cumsum(steps)[:-1]])) % 2048
    k = phase.astype(np.int64)
    d += vol * (tab[k] + (tab[k + 1] - tab[k]) * (phase - k))
    return d


def add_partial(d: np.ndarray, hz: float, vol: float, tau: float, drop: float = 0.0, drop_t: float = 0.05) -> np.ndarray:
    """Adds a decaying sine whose pitch can sag from hz (1 + drop) to hz."""
    t = np.arange(len(d)) / SR
    steps = TAU * hz * (1 + drop * np.exp(-t / drop_t)) / SR
    phase = np.concatenate([[0.0], np.cumsum(steps)[:-1]])
    d += vol * np.exp(-t / tau) * np.sin(phase)
    return d


def biquad(d: np.ndarray, kind: str, f: float, q: float = 0.707, loop: bool = False) -> np.ndarray:
    """An RBJ biquad (lp, hp or bp). `loop` runs it once first, so a looped sample stays seamless."""
    w = TAU * f / SR
    cs, al = math.cos(w), math.sin(w) / (2 * q)
    a0, a1, a2 = 1 + al, -2 * cs, 1 - al
    if kind == "lp":
        b1 = 1 - cs
        b0 = b2 = b1 / 2
    elif kind == "hp":
        b1 = -(1 + cs)
        b0 = b2 = (1 + cs) / 2
    else:
        b0, b1, b2 = al, 0.0, -al
    b0, b1, b2, a1, a2 = b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0
    src = d.tolist()
    out = src
    x1 = x2 = y1 = y2 = 0.0
    for final in ((False, True) if loop else (True,)):
        res = [0.0] * len(src)
        for i, x in enumerate(src):
            y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
            x2, x1, y2, y1 = x1, x, y1, y
            res[i] = y
        if final:
            out = res
    return np.array(out)


def shape(d: np.ndarray, fn) -> np.ndarray:
    """Multiplies by a function of time in seconds (given the whole time axis at once)."""
    return d * fn(np.arange(len(d)) / SR)


def mix_in(d: np.ndarray, s: np.ndarray, vol: float) -> np.ndarray:
    n = min(len(d), len(s))
    d[:n] += s[:n] * vol
    return d


# ---- BRR (audio.js lines 70 to 100) ----------------------------------------------------------------------------
BRR_F = ((0.0, 0.0), (15 / 16, 0.0), (61 / 32, -15 / 16), (115 / 64, -13 / 16))


def brr(d: np.ndarray) -> np.ndarray:
    """Encodes to BRR and decodes back: 16-sample blocks of 4-bit residuals, each block with one shift and one of
    four prediction filters, picked for the least squared error. The first block uses filter 0, as a loop start
    must. Returns the decoded signal, which is what the instrument sounds like on the chip."""
    x = (np.asarray(d, dtype=np.float64) * 32767).tolist()
    n = len(x)
    out = [0.0] * n
    p1 = p2 = 0.0
    floor = math.floor
    for b in range(0, n, 16):
        blk = x[b:b + 16]
        best_err = math.inf
        best = blk
        n1 = n2 = 0.0
        for c1, c2 in (BRR_F if b else BRR_F[:1]):
            mx = 0.0
            q1, q2 = p1, p2
            for v in blk:
                e = abs(v - c1 * q1 - c2 * q2)
                if e > mx:
                    mx = e
                q2, q1 = q1, v
            s0 = 0
            while s0 < 12 and mx > 7 * (1 << s0):
                s0 += 1
            for s in range(max(0, s0 - 1), s0 + 1):
                step = 1 << s
                err = 0.0
                q1, q2 = p1, p2
                tmp = []
                for v in blk:
                    pred = c1 * q1 + c2 * q2
                    nib = floor((v - pred) / step + 0.5)
                    nib = -8 if nib < -8 else 7 if nib > 7 else nib
                    y = pred + nib * step
                    y = -32768.0 if y < -32768 else 32767.0 if y > 32767 else y
                    err += (v - y) * (v - y)
                    tmp.append(y)
                    q2, q1 = q1, y
                if err < best_err:
                    best_err, best, n1, n2 = err, tmp, q1, q2
        out[b:b + 16] = best
        p1, p2 = n1, n2
    return np.array(out) / 32768


def finish(d: np.ndarray, f0: float, loop: bool, env: dict | None = None) -> Inst:
    """Normalizes to a 0.9 peak, passes through BRR and wraps as an instrument (audio.js `add`)."""
    pk = float(np.abs(d).max())
    return Inst(brr(d * 0.9 / (pk or 1)), f0, loop, env or {})


# ---- the instruments (audio.js `buildSamples`, lines 113 to 204) ------------------------------------------------
def build(seed: int = SEED, upto: str | None = None) -> dict[str, Inst]:
    """Builds the bank in the browser game's order, from one random source. `upto` stops after that instrument
    (the source is one stream, so only a leading part of the bank can be built alone)."""
    rng = Rng(seed)
    exp, tanh = np.exp, np.tanh
    out: dict[str, Inst] = {}

    def rnd() -> float:
        return rng.random() * 2048

    def steps():
        # Chip waves for sound effects.
        for name, duty in (("sq12", 0.125), ("sq25", 0.25), ("sq50", 0.5)):
            yield name, finish(add_osc(buf(0.25), cycle(pulse(duty, 15)), 440, 1), 440, True)
        yield "saw", finish(add_osc(buf(0.25), cycle(saw(15)), 440, 1), 440, True)
        yield "sine", finish(add_osc(buf(0.25), SINE, 440, 1), 440, True)
        yield "noise", finish(rng.white(length(0.5)), 1000, True, {"a": 0.001, "r": 0.02})

        # Lead: saw plus a hollow square, two voices a few cents apart, with a slow vibrato.
        lead_tab = cycle([a * 0.6 + (0 if k % 2 else 0.4 / (k + 1)) for k, a in enumerate(saw(14))])
        d = add_osc(buf(1), lead_tab, 440, 0.55, 0.004)
        d = add_osc(d, lead_tab, 442, 0.45, 0.004, rnd())
        yield "lead", finish(biquad(d, "lp", 4500, 0.7, True), 440, True, {"a": 0.01, "d": 0.4, "s": 0.75, "r": 0.1})

        saw28 = cycle(saw(28))
        d = add_osc(buf(1), saw28, 220, 0.5)
        d = add_osc(d, saw28, 221, 0.5, 0, rnd())
        yield "brass", finish(biquad(d, "lp", 2400, 0.8, True), 220, True, {"a": 0.06, "d": 0.4, "s": 0.7, "r": 0.15})

        # Supersaw strings: seven saws spread over +-3 Hz.
        d, tab = buf(1), cycle(saw(30, 1.1))
        for off in (-3, -2, -1, 0, 1, 2, 3):
            add_osc(d, tab, 220 + off, 1 / 7, 0, rnd())
        d = biquad(biquad(d, "lp", 3200, 0.7, True), "hp", 160, 0.7, True)
        yield "strings", finish(d, 220, True, {"a": 0.3, "r": 0.5})

        # Choir "aah": harmonics weighted by the vowel's formants, three singers with vibrato.
        def res(f: float, c: float, bw: float) -> float:
            return 1 / (1 + ((f - c) / bw) ** 2)

        def formant(f: float) -> float:
            return res(f, 750, 110) + 0.6 * res(f, 1150, 120) + 0.25 * res(f, 2800, 180) + 0.04

        d, tab = buf(1), cycle([(0.5 if k < 2 else 0) + formant((k + 1) * 220) / (k + 1) * 3 for k in range(30)])
        for hz in (219, 220, 221):
            add_osc(d, tab, hz, 1 / 3, 0.006, rnd())
        yield "choir", finish(d, 220, True, {"a": 0.35, "r": 0.5})

        # Hoover: detuned saws and a narrow pulse over a sub sine (the voice bends it into each note).
        d, s, p = buf(1), cycle(saw(40)), cycle(pulse(0.3, 40))
        add_osc(d, s, 110, 0.35)
        add_osc(d, s, 108, 0.3, 0, rnd())
        add_osc(d, p, 112, 0.3, 0, rnd())
        add_osc(d, SINE, 55, 0.35)
        yield "hoover", finish(biquad(d, "lp", 3200, 0.9, True), 110, True, {"a": 0.01, "d": 0.5, "s": 0.8, "r": 0.2})

        # Reese: two saws 16 cents apart, darkened.
        s = cycle(saw(40))
        d = add_osc(buf(1), s, 110, 0.5)
        d = add_osc(d, s, 111, 0.5, 0, rnd())
        yield "reese", finish(biquad(d, "lp", 1400, 0.9, True), 110, True, {"a": 0.004, "d": 0.25, "s": 0.8, "r": 0.05})

        yield "sub", finish(add_osc(buf(0.5), cycle([1, 0.25, 0.1]), 110, 1), 110, True, {"a": 0.005, "r": 0.06})
        yield "organ", finish(add_osc(buf(0.5), cycle([1, 0.8, 0.6, 0.5, 0, 0.3, 0, 0.25, 0, 0.1]), 220, 1), 220, True,
                              {"a": 0.002, "d": 0.2, "s": 0.35, "r": 0.06})

        # Rave piano: two slightly detuned strings per note, stretched partials, hammer knock.
        d = buf(2)
        for k in range(1, 17):
            for det in (0, 0.7):
                hz = k * (262 + det) * math.sqrt(1 + 0.0003 * k * k)
                if hz < 9000:
                    add_partial(d, hz, 0.5 / k ** 1.1, 1.8 / (1 + 0.4 * k))
        mix_in(d, shape(biquad(rng.white(length(0.03)), "bp", 2500, 0.8), lambda t: exp(-t / 0.004)), 0.3)
        yield "piano", finish(d, 262, False, {"r": 0.2})

        # FM electric piano and bell.
        t = np.arange(length(2)) / SR
        w = TAU * 262 * t
        d = np.sin(w + (1.6 * exp(-t / 0.3) + 0.25) * np.sin(w)) * exp(-t / 1.1) + 0.12 * np.sin(w * 14) * exp(-t / 0.04)
        yield "epiano", finish(d, 262, False, {"r": 0.25})
        w = TAU * 523 * t
        d = np.sin(w + 2.2 * exp(-t / 0.5) * np.sin(w * 3.5)) * exp(-t / 0.8) * np.minimum(1, t / 0.002)
        yield "bell", finish(d, 523, False, {"r": 0.5})

        # Orchestra hit: strings and brass on root, fifth and octaves, a bow scrape and a timpani thump.
        d, s = buf(0.9), cycle(saw(40))
        for hz, vol in ((131, 0.3), (131.7, 0.25), (196.5, 0.2), (262, 0.25), (262.9, 0.2), (393.2, 0.12), (524, 0.1)):
            add_osc(d, s, hz, vol, 0, rnd())
        d = shape(d, lambda t: np.minimum(1, t / 0.004) * (exp(-t / 0.22) + 0.15 * exp(-t / 0.6)))
        mix_in(d, shape(biquad(rng.white(len(d)), "bp", 1500, 0.8), lambda t: exp(-t / 0.05)), 0.5)
        add_partial(d, 65.5, 0.6, 0.15)
        yield "orch", finish(biquad(d, "lp", 5000), 131, False, {"r": 0.3})

        # Timpani: drum-head modes that sag in pitch right after the mallet strike.
        d = buf(2)
        for r, vol, tau in ((1, 1, 1.3), (1.5, 0.5, 0.9), (1.98, 0.35, 0.7), (2.44, 0.2, 0.45), (2.9, 0.12, 0.3)):
            add_partial(d, 87 * r, vol, tau, 0.02, 0.06)
        mix_in(d, shape(biquad(rng.white(length(0.05)), "lp", 800), lambda t: exp(-t / 0.01)), 0.6)
        yield "timp", finish(d, 87, False, {"r": 0.5})

        # Breakbeat kit.
        d = buf(0.4)
        add_partial(d, 45, 1, 0.2, 2.6, 0.035)
        mix_in(d, shape(rng.white(length(0.01)), lambda t: exp(-t / 0.002)), 0.3)
        yield "kick", finish(tanh(1.6 * d), 440, False)
        d = buf(0.3)
        add_partial(d, 185, 0.6, 0.05)
        add_partial(d, 330, 0.3, 0.04)
        mix_in(d, shape(biquad(rng.white(len(d)), "hp", 1500), lambda t: exp(-t / 0.12)), 0.9)
        yield "snare", finish(tanh(1.4 * d), 440, False)
        yield "hat", finish(shape(biquad(rng.white(length(0.1)), "hp", 7000), lambda t: exp(-t / 0.018)), 440, False)
        yield "ohat", finish(shape(biquad(rng.white(length(0.45)), "hp", 6500), lambda t: exp(-t / 0.13)), 440, False)
        d = shape(biquad(rng.white(length(1.5)), "hp", 3500), lambda t: exp(-t / 0.55))
        for hz in (3120, 4200, 5470):
            add_partial(d, hz, 0.1, 0.4)
        yield "crash", finish(d, 440, False)
        d = shape(biquad(rng.white(length(1)), "hp", 6000), lambda t: 0.35 * exp(-t / 0.35))
        for hz in (2520, 3470, 5200):
            add_partial(d, hz, 0.25, 0.6)
        yield "ride", finish(d, 440, False)
        d = shape(biquad(rng.white(length(0.3)), "bp", 1200, 0.8),
                  lambda t: np.where(t < 0.03, exp(-(t % 0.01) / 0.003), exp(-(t - 0.03) / 0.08)))
        yield "clap", finish(d, 440, False)

        # Explosion: brown rumble with crackle, pitched down by the effects.
        n = length(1.8)
        w = rng.white(n).tolist()
        vals = [0.0] * n
        b = 0.0
        for i in range(n):
            b = b * 0.995 + w[i] * 0.05
            vals[i] = b + (w[i] * 2 if rng.random() < 0.004 * math.exp(-i / SR / 0.3) else 0.0)
        d = shape(biquad(np.array(vals), "lp", 1500), lambda t: np.minimum(1, t / 0.005) * exp(-t / 0.5))
        yield "boom", finish(d, 440, False)

    for name, inst in steps():
        out[name] = inst
        if name == upto:
            return out
    out.update(build_rave())
    return out


def swept(f0: float, seconds: float, cut0: float, cut1: float, tau: float, shape_of=lambda k: 1 / k, top: float = 12000) -> np.ndarray:
    """A harmonic tone whose low-pass closes from cut0 to cut1 Hz with time constant tau, drawn partial by
    partial so nothing aliases: the pluck of a synth bass or a stab."""
    t = np.arange(length(seconds)) / SR
    cut = cut1 + (cut0 - cut1) * np.exp(-t / tau)
    d = np.zeros(len(t))
    k = 1
    while f0 * k < top:
        amp = shape_of(k)
        if amp:
            d += amp / (1 + (f0 * k / cut) ** 4) * np.sin(TAU * f0 * k * t + 0.7 * k)
        k += 1
    return d


def build_rave(seed: int = RAVE_SEED) -> dict[str, Inst]:
    """The second group of instruments. Its own random source, so the first 27 never change."""
    rng = Rng(seed)
    exp, tanh = np.exp, np.tanh
    out: dict[str, Inst] = {}

    # Deep sub: a sine with a little second and third harmonic, gently driven so small speakers still hear it.
    d = add_osc(buf(0.5), cycle([1, 0.22, 0.08, 0.02]), 54, 1)
    out["subdeep"] = finish(tanh(1.6 * d) / math.tanh(1.6), 54, True, {"a": 0.004, "r": 0.07})

    # Rolling bass: a saw and a hollow square whose filter snaps shut on each note, over its own sine.
    t = np.arange(length(0.7)) / SR
    d = swept(55, 0.7, 2600, 240, 0.06, lambda k: 1 / k + (0.6 / k if k % 2 else 0))
    d = d / np.abs(d).max() * 0.8 + 0.9 * np.sin(TAU * 55 * t)
    out["bassroll"] = finish(tanh(1.8 * d * (0.25 + 0.75 * exp(-t / 0.45))), 55, False, {"a": 0.002, "r": 0.03})

    # Rave stabs: one sampled chord (major or minor), three detuned saws a note, the filter closing fast.
    for name, third in (("stabmaj", 4), ("stabmin", 3)):
        d = np.zeros(length(0.9))
        for semi in (0, third, 7, 12):
            for det in (-0.6, 0.0, 0.7):
                d += swept(131 * 2 ** (semi / 12) + det, 0.9, 7000, 1100, 0.09, top=10000)
        t = np.arange(len(d)) / SR
        d *= np.minimum(1, t / 0.002) * (exp(-t / 0.28) + 0.12 * exp(-t / 0.9))
        out[name] = finish(d, 131, False, {"a": 0.002, "r": 0.12})

    # Break kit: punchier and grittier than the first kit.
    d = buf(0.36)
    add_partial(d, 47, 1, 0.15, 2.6, 0.022)
    mix_in(d, shape(biquad(rng.white(length(0.02)), "hp", 2500), lambda t: exp(-t / 0.0025)), 0.5)
    out["bkick"] = finish(tanh(2.4 * d), 440, False)
    d = buf(0.34)
    add_partial(d, 196, 0.7, 0.045, 0.5, 0.012)
    add_partial(d, 331, 0.35, 0.03, 0.4, 0.01)
    mix_in(d, shape(biquad(rng.white(len(d)), "bp", 2400, 0.5), lambda t: exp(-t / 0.085)), 1.0)
    mix_in(d, shape(biquad(rng.white(len(d)), "hp", 5000), lambda t: exp(-t / 0.035)), 0.7)
    mix_in(d, shape(biquad(rng.white(len(d)), "bp", 900, 0.7), lambda t: 0.25 * exp(-t / 0.16)), 1.0)   # the room
    out["bsnare"] = finish(tanh(2.2 * d), 440, False)
    for name, seconds, tau in (("bhat", 0.08, 0.016), ("bohat", 0.4, 0.11)):
        t = np.arange(length(seconds)) / SR
        metal = sum(np.sign(np.sin(TAU * hz * t + i)) for i, hz in enumerate((3417, 4721, 5633, 6803, 8141, 9377)))
        d = biquad(metal / 6 + 0.8 * rng.white(len(t)), "hp", 7000)
        out[name] = finish(d * exp(-t / tau), 440, False)
    d = buf(0.45)
    add_partial(d, 110, 1, 0.16, 0.9, 0.03)
    mix_in(d, shape(biquad(rng.white(length(0.02)), "bp", 1200, 0.8), lambda t: exp(-t / 0.004)), 0.3)
    out["tom"] = finish(tanh(1.5 * d), 110, False, {"r": 0.05})

    # Bright rave piano: the first piano's strings with a harder hammer and more top.
    d = buf(1.6)
    for k in range(1, 22):
        for det in (-0.5, 0.6):
            hz = k * (262 + det) * math.sqrt(1 + 0.00035 * k * k)
            if hz < 11000:
                add_partial(d, hz, 0.5 / k ** 0.85, 1.3 / (1 + 0.35 * k))
    mix_in(d, shape(biquad(rng.white(length(0.03)), "bp", 3500, 0.7), lambda t: exp(-t / 0.003)), 0.45)
    out["pianobright"] = finish(d, 262, False, {"r": 0.18})
    return out


# ---- the cached bank ---------------------------------------------------------------------------------------------
_BANK: dict[str, Inst] | None = None


def cache_path() -> Path:
    digest = hashlib.sha256(Path(__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:12]
    return CACHE_DIR / f"bank_{digest}.npz"


def bank() -> dict[str, Inst]:
    """The whole bank, built once a process and cached on disk by a hash of this file."""
    global _BANK
    if _BANK is not None:
        return _BANK
    path = cache_path()
    use_cache = not os.environ.get("CHIMERA_AUDIO_NOCACHE")
    if use_cache and path.is_file():
        with np.load(path) as z:
            _BANK = {n: Inst(z[n], float(z[n + ".f0"]), bool(z[n + ".loop"]),
                             dict(zip(("a", "d", "s", "sr", "r"), z[n + ".env"].tolist()))) for n in NAMES}
        return _BANK
    _BANK = build()
    if use_cache:
        path.parent.mkdir(parents=True, exist_ok=True)
        arrays: dict[str, np.ndarray] = {}
        for n, inst in _BANK.items():
            arrays[n] = inst.data
            arrays[n + ".f0"] = np.array(inst.f0)
            arrays[n + ".loop"] = np.array(inst.loop)
            arrays[n + ".env"] = np.array([inst.env[k] for k in ("a", "d", "s", "sr", "r")])
        tmp = path.with_suffix(".tmp.npz")
        np.savez(tmp, **arrays)
        os.replace(tmp, path)
    return _BANK


def main() -> int:
    print(f"{'name':<12}{'f0':>6}  {'loop':<5}{'seconds':>8}  envelope (a d s sr r)")
    for name, inst in bank().items():
        e = inst.env
        print(f"{name:<12}{inst.f0:>6g}  {'yes' if inst.loop else 'no':<5}{inst.dur:>8.3f}  "
              f"{e['a']:g} {e['d']:g} {e['s']:g} {e['sr']:g} {e['r']:g}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
