"""The voice and the output chain of the sound tool: what `legacy/js/audio.js` builds from the browser's Web
Audio nodes, as arithmetic on arrays. The plan is docs/designs/phase-b.md (sections 2.3 to 2.5).

A `Mix` collects voices into a dry bus and an echo-send bus; `chain` runs the echo, the 12 kHz low-pass, the
compressor and the master volume over them. Nothing here reads a clock or a random source: the same calls give
the same samples.

Where the browser itself shaped the sound, this follows the browser (Chrome):
  - a sample is read with straight-line interpolation at the output rate;
  - the playback rate is worked out once per 128 output samples (and is 1 until the note's own first step);
  - a low-pass node takes its Q in decibels;
  - the compressor is a port of Chrome's (soft knee from the threshold, adaptive release, 6 ms look-ahead,
    a fixed make-up gain). Its 6 ms delay is taken back out.
"""
import math

import numpy as np

import instruments
from instruments import Inst

SR = 48000            # the output rate: this PC's sound card rate, where the browser game was heard
QUANTUM = 128         # the browser works in blocks of this many samples
MASTER = 0.6
SFX_BUS = 0.7
SONG_BUS = 0.5
OUT_LOWPASS = (12000.0, 0.5)     # Hz, Q in dB
ECHO_Q_DB = 1.0
DEFAULT_ECHO = {"delay": 0.128, "fb": 0.3, "mix": 0.3, "tone": 3500.0}
FEEDBACK_LAG = QUANTUM   # the browser feeds the echo back one block late
VIB_HZ = 5.5
VIB_DELAY = 0.12


# ---- one voice ---------------------------------------------------------------------------------------------------
def envelope(t: np.ndarray, dur: float, vol: float, env: dict) -> np.ndarray:
    """The gain at each time `t` (seconds from key-on): a straight attack to `vol`, a decay toward vol * s, an
    optional sustain fade, and from key-off (`dur`) a straight release to nothing."""
    a = min(env["a"], dur * 0.5)
    d, s, sr, r = env["d"], env["s"], env["sr"], env["r"]

    def held(x):
        g = vol * s + vol * (1 - s) * np.exp(-(x - a) / d) if d else np.full_like(np.asarray(x, dtype=float), vol)
        ts = a + d * 3
        if sr and ts < dur:
            at_ts = vol * s + vol * (1 - s) * math.exp(-(ts - a) / d) if d else vol
            g = np.where(x >= ts, at_ts * np.exp(-(np.maximum(x, ts) - ts) / sr), g)
        return g

    at_off = float(held(np.array([dur]))[0])
    out = np.where(t < a, vol * t / a if a > 0 else vol, held(np.maximum(t, a)))
    rel = at_off * (1 - (t - dur) / r) if r > 0 else np.zeros_like(t)
    out = np.where(t >= dur, np.maximum(rel, 0.0), out)
    return np.where(t < 0, 0.0, out)


def swell(t: np.ndarray, dur: float, vol: float) -> np.ndarray:
    """A straight rise over the whole note, then a 30 ms fall."""
    up = 0.0001 + (vol - 0.0001) * t / dur
    down = vol * (1 - (t - dur) / 0.03)
    return np.where(t < 0, 0.0, np.where(t < dur, up, np.maximum(down, 0.0)))


def rate_at(t: np.ndarray, base: float, dur: float, f0: float, bend: float | None, bend_t: float,
            slide: float | None, vib: float, first: float = 0.0) -> np.ndarray:
    """The playback rate at each time `t` (seconds from key-on). `first` is the time of the first 128-sample
    block boundary at or after key-on: until then the rate is 1 (the browser's default), and the glides start
    there, not at key-on, while still ending when they were asked to."""
    rate = np.full(len(t), base)
    ts = first
    if bend:
        v0 = base * 2 ** (bend / 12)
        if bend_t > first:
            rate = np.where(t < bend_t, v0 * (base / v0) ** (np.clip(t - first, 0, None) / (bend_t - first)), rate)
        ts = max(bend_t, first)
    if slide:
        target = max(0.01, slide / f0)
        if dur > ts:
            frac = np.clip((t - ts) / (dur - ts), 0, 1)
            rate = np.where(t >= ts, base * (target / base) ** frac, rate)
        else:
            rate = np.where(t >= ts, target, rate)
    if vib:
        rate = rate + np.where(t >= VIB_DELAY, base * vib * np.sin(2 * math.pi * VIB_HZ * (t - VIB_DELAY)), 0.0)
    return np.where(t < first, 1.0, rate)


def voice(inst: Inst, hz: float, dur: float, start: float = 0.0, vol: float = 1.0, bend: float | None = None,
          bend_t: float | None = None, slide: float | None = None, vib: float = 0.0, swell_in: bool = False,
          env: dict | None = None) -> tuple[np.ndarray, int]:
    """One note as mono samples at the output rate, and the output sample its first one belongs on. `start` is
    the key-on time in output samples; it need not be whole (the browser starts a note between samples), and
    it fixes where the 128-sample pitch steps fall."""
    e = {**inst.env, **(env or {})}
    end = dur + (0.03 if swell_in else e["r"])
    if abs(start - round(start)) < 1e-6:
        start = float(round(start))
    first_frame = int(math.ceil(start))
    n = max(1, int(math.ceil(end * SR)))
    frame = first_frame + np.arange(n)
    t = (frame - start) / SR
    gain = swell(t, dur, vol) if swell_in else envelope(t, dur, vol, e)
    # The rate is read at the start of each 128-sample block of the output.
    boundary = math.ceil(start / QUANTUM) * QUANTUM
    block_t = (frame // QUANTUM * QUANTUM - start) / SR
    rate = rate_at(block_t, hz / inst.f0, dur, inst.f0, bend, bend_t or 0.08, slide, vib, (boundary - start) / SR)
    rate = rate * (inst.sr / SR)
    pos = (first_frame - start) * rate[0] + np.concatenate([[0.0], np.cumsum(rate)[:-1]])
    data, size = inst.data, len(inst.data)
    k = np.floor(pos).astype(np.int64)
    frac = pos - k
    if inst.loop:
        a, b = data[k % size], data[(k + 1) % size]
    else:
        live = k < size
        k = np.minimum(k, size - 1)
        a, b = data[k], data[np.minimum(k + 1, size - 1)]
        gain = np.where(live, gain, 0.0)
    return (a + (b - a) * frac) * gain, first_frame


# ---- panning and the buses -----------------------------------------------------------------------------------------
def pan_gains(voice_pan: float = 0.0, track_pan: float = 0.0) -> tuple[float, float]:
    """Left and right gains of a mono voice after its own pan and then its track's. A pan of 0 means no panner,
    so the voice is at full level on both sides; a panner is equal-power."""
    left, right = 1.0, 1.0
    stereo = False
    if voice_pan:
        x = (max(-1.0, min(1.0, voice_pan)) + 1) / 2 * math.pi / 2
        left, right, stereo = math.cos(x), math.sin(x), True
    if track_pan:
        p = max(-1.0, min(1.0, track_pan))
        if not stereo:
            x = (p + 1) / 2 * math.pi / 2
            left, right = math.cos(x), math.sin(x)
        elif p <= 0:
            x = (p + 1) * math.pi / 2
            left, right = left + right * math.cos(x), right * math.sin(x)
        else:
            x = p * math.pi / 2
            left, right = left * math.cos(x), right + left * math.sin(x)
    return left, right


def pan_bus(bus: np.ndarray, pan: float) -> np.ndarray:
    """A stereo bus through the browser's panner (its rule for stereo input)."""
    if not pan:
        return bus
    p = max(-1.0, min(1.0, pan))
    left, right = bus
    if p <= 0:
        x = (p + 1) * math.pi / 2
        return np.stack([left + right * math.cos(x), right * math.sin(x)])
    x = p * math.pi / 2
    return np.stack([left * math.cos(x), right + left * math.sin(x)])


def drive(bus: np.ndarray, amount: float) -> np.ndarray:
    """Soft saturation of a track's bus: quiet detail comes up, peaks round off. Full level stays full level."""
    return np.tanh(amount * bus) / math.tanh(amount)


class Mix:
    """The two buses voices are added to: what goes straight to the output chain, and what goes to the echo."""

    def __init__(self, frames: int) -> None:
        self.dry = np.zeros((2, frames))
        self.send = np.zeros((2, frames))
        self.verb = np.zeros((2, frames))      # what goes to the hall reverb (the clean chain only)

    def add(self, y: np.ndarray, start: int, gains: tuple[float, float], dry: float, send: float, verb: float = 0.0) -> None:
        end = min(start + len(y), self.dry.shape[1])
        if end <= start:
            return
        y = y[:end - start]
        for c in (0, 1):
            if dry:
                self.dry[c, start:end] += y * (gains[c] * dry)
            if send:
                self.send[c, start:end] += y * (gains[c] * send)
            if verb:
                self.verb[c, start:end] += y * (gains[c] * verb)


# ---- filters ---------------------------------------------------------------------------------------------------------
def lowpass_response(freq: float, q_db: float, limit: int = 4096) -> np.ndarray:
    """The impulse response of the browser's low-pass node, cut off where it has died away (below 1e-12), so the
    filter can be run as a convolution."""
    w = 2 * math.pi * min(freq, SR / 2 - 1) / SR
    alpha = math.sin(w) / (2 * 10 ** (q_db / 20))
    cs = math.cos(w)
    a0 = 1 + alpha
    b0, b1, b2, a1, a2 = (1 - cs) / 2 / a0, (1 - cs) / a0, (1 - cs) / 2 / a0, -2 * cs / a0, (1 - alpha) / a0
    h = []
    x1 = x2 = y1 = y2 = 0.0
    quiet = 0
    for i in range(limit):
        x = 1.0 if i == 0 else 0.0
        y = b0 * x + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        x2, x1, y2, y1 = x1, x, y1, y
        h.append(y)
        quiet = quiet + 1 if abs(y) < 1e-12 else 0
        if quiet >= 16:
            break
    return np.array(h)


def lowpass(x: np.ndarray, freq: float, q_db: float) -> np.ndarray:
    h = lowpass_response(freq, q_db)
    return np.stack([np.convolve(ch, h)[:x.shape[1]] for ch in x])


def echo(send: np.ndarray, cfg: dict) -> np.ndarray:
    """The shared echo: a delay line whose output passes a low-pass and feeds back. Returns what it adds to the
    mix."""
    delay = max(QUANTUM, int(round(min(0.24, cfg["delay"]) * SR)))
    fb, level = cfg["fb"], cfg["mix"]
    h = lowpass_response(cfg.get("tone") or 3500.0, ECHO_Q_DB)
    taps = len(h) - 1
    n = send.shape[1]
    out = np.zeros((2, n))
    pad = delay + taps
    for c in (0, 1):
        line = np.zeros(n + pad)          # what entered the delay line, `pad` samples of silence first
        for b in range(0, n, delay):
            e = min(n, b + delay)
            wet = np.convolve(line[b - delay - taps + pad:e - delay + pad], h, mode="valid")
            out[c, b:e] = wet
            late = np.concatenate([np.zeros(max(0, FEEDBACK_LAG - b)), out[c, max(0, b - FEEDBACK_LAG):e - FEEDBACK_LAG]])
            line[b + pad:e + pad] = send[c, b:e] + fb * late
    return out * level


# ---- the compressor (a port of Chrome's DynamicsCompressorKernel) -------------------------------------------------
COMP = {"threshold": -12.0, "knee": 30.0, "ratio": 4.0, "attack": 0.003, "release": 0.25, "predelay": 0.006}
_ZONES = (0.09, 0.16, 0.42, 0.98)


def _db(x: float) -> float:
    return 20 * math.log10(x) if x > 0 else -1000.0


def _lin(db: float) -> float:
    return 10 ** (db / 20)


class Curve:
    """The compressor's static curve: straight up to the threshold, a soft knee, then the ratio."""

    def __init__(self, threshold: float, knee: float, ratio: float) -> None:
        self.lin_threshold = _lin(threshold)
        self.knee_db = threshold + knee
        self.knee_lin = _lin(self.knee_db)
        self.slope = 1 / ratio
        lo, hi, k = 0.1, 10000.0, 5.0
        for _ in range(15):               # the knee's sharpness, found by the same search the browser makes
            if self._slope_at(self.knee_lin, k) < self.slope:
                hi = k
            else:
                lo = k
            k = math.sqrt(lo * hi)
        self.k = k
        self.y_knee_db = _db(float(self._knee(np.array([self.knee_lin]), k)[0]))
        self.makeup = (1 / float(self.shape(np.array([1.0]))[0])) ** 0.6

    def _knee(self, x: np.ndarray, k: float) -> np.ndarray:
        over = np.maximum(x - self.lin_threshold, 0.0)
        return np.where(x < self.lin_threshold, x, self.lin_threshold + (1 - np.exp(-k * over)) / k)

    def _slope_at(self, x: float, k: float) -> float:
        if x < self.lin_threshold:
            return 1.0
        y = self._knee(np.array([x, x * 1.001]), k)
        return (_db(float(y[1])) - _db(float(y[0]))) / (_db(x * 1.001) - _db(x))

    def shape(self, x: np.ndarray) -> np.ndarray:
        with np.errstate(divide="ignore"):
            x_db = 20 * np.log10(np.maximum(x, 1e-30))
        ratio_part = 10 ** ((self.y_knee_db + self.slope * (x_db - self.knee_db)) / 20)
        return np.where(x < self.knee_lin, self._knee(x, self.k), ratio_part)


_CURVE: Curve | None = None


def compress(x: np.ndarray) -> np.ndarray:
    """The browser's compressor at the game's settings, starting settled (as it is in a page that has been open
    a moment), with its look-ahead delay removed: the output lines up with the input."""
    global _CURVE
    if _CURVE is None:
        _CURVE = Curve(COMP["threshold"], COMP["knee"], COMP["ratio"])
    curve = _CURVE
    n = x.shape[1]
    predelay = int(COMP["predelay"] * SR)
    attack_frames = max(0.001, COMP["attack"]) * SR
    release_frames = SR * COMP["release"]
    sat_release_frames = 0.0025 * SR
    y1, y2, y3, y4 = (release_frames * z for z in _ZONES)
    ka = 0.9999999999999998 * y1 + 1.8432219684323923e-16 * y2 - 1.9373394351676423e-16 * y3 + 8.824516011816245e-18 * y4
    kb = -1.5788320352845888 * y1 + 2.3305837032074286 * y2 - 0.9141194204840429 * y3 + 0.1623677525612032 * y4
    kc = 0.5334142869106424 * y1 - 1.272736789213631 * y2 + 0.9258856042207512 * y3 - 0.18656310191776226 * y4
    kd = 0.08783463138207234 * y1 - 0.1694162967925622 * y2 + 0.08588057951595272 * y3 - 0.00429891410546283 * y4
    ke = -0.042416883008123074 * y1 + 0.1115693827987602 * y2 - 0.09764676325265872 * y3 + 0.028494263462021576 * y4

    # Everything that depends only on the input, worked out at once. The detector looks `predelay` samples ahead
    # of the sound it is applied to.
    level = np.abs(x).max(axis=0)
    level = np.concatenate([level[predelay:], np.zeros(predelay)]) if n > predelay else np.zeros(n)
    pad = (-n) % 32
    level = np.concatenate([level, np.zeros(pad)])
    atten = np.where(level <= 0.0001, 1.0, curve.shape(level) / np.maximum(level, 1e-30))
    atten_db = np.maximum(2.0, -20 * np.log10(np.maximum(atten, 1e-30)))
    sat_rate = 10 ** (atten_db / sat_release_frames / 20) - 1
    quiet = (atten.reshape(-1, 32) >= 1.0).all(axis=1).tolist()
    atten_l, rate_l = atten.tolist(), sat_rate.tolist()
    gain = np.ones(len(level))
    detector, comp_gain, max_attack = 1.0, 1.0, -1.0
    half_pi = math.pi / 2
    sin, asin = math.sin, math.asin
    for div in range(len(level) // 32):
        if quiet[div] and detector >= 1.0 and comp_gain >= 1.0:
            max_attack = -1.0
            continue
        scaled = asin(min(1.0, detector)) / half_pi
        if scaled > comp_gain:               # releasing: faster the more it is compressed
            max_attack = -1.0
            diff = _db(comp_gain / scaled)
            xr = 0.25 * (max(-12.0, min(0.0, diff)) + 12)
            frames = ka + kb * xr + kc * xr ** 2 + kd * xr ** 3 + ke * xr ** 4
            env_rate = _lin(5 / frames)
        else:                                # attacking, at a rate set by the largest step met so far
            diff = _db(comp_gain / scaled) if scaled > 0 else 1.0
            if max_attack == -1 or max_attack < diff:
                max_attack = diff
            env_rate = 1 - (0.25 / max(0.5, max_attack)) ** (1 / attack_frames)
        base = div * 32
        vals = [0.0] * 32
        for j in range(32):
            a = atten_l[base + j]
            detector += (a - detector) * (rate_l[base + j] if a > detector else 1.0)
            if detector > 1.0:
                detector = 1.0
            if env_rate < 1:
                comp_gain += (scaled - comp_gain) * env_rate
            else:
                comp_gain *= env_rate
                if comp_gain > 1.0:
                    comp_gain = 1.0
            vals[j] = sin(half_pi * comp_gain)
        gain[base:base + 32] = vals
    return x * (gain[:n] * curve.makeup)


# ---- the whole output chain --------------------------------------------------------------------------------------
def chain(dry: np.ndarray, send: np.ndarray, echo_cfg: dict | None = None) -> np.ndarray:
    """Dry and echo-send buses to finished stereo: echo, 12 kHz low-pass, compressor, master volume."""
    cfg = {**DEFAULT_ECHO, **(echo_cfg or {})}
    mix = dry + echo(send, cfg)
    return compress(lowpass(mix, *OUT_LOWPASS)) * MASTER


def chain_loop(dry: np.ndarray, send: np.ndarray, frames: int, echo_cfg: dict | None = None) -> np.ndarray:
    """One seamless loop of `frames` samples. Whatever runs past the loop's end (releases, drum tails) is folded
    back into its start, and the chain is run over two passes so the echo and the compressor are already in
    their steady state when the kept pass begins: the last sample leads into the first."""
    def fold(x: np.ndarray) -> np.ndarray:
        out = np.zeros((2, frames))
        for b in range(0, x.shape[1], frames):
            part = x[:, b:b + frames]
            out[:, :part.shape[1]] += part
        return out

    d, s = fold(dry), fold(send)
    extra = int(COMP["predelay"] * SR) + QUANTUM
    twice = [np.concatenate([v, v, v[:, :extra]], axis=1) for v in (d, s)]
    return chain(twice[0], twice[1], echo_cfg)[:, frames:2 * frames]


def echo_tail(cfg: dict) -> float:
    """Seconds the echo takes to fall 80 dB after its input stops."""
    fb = max(1e-6, min(0.95, cfg["fb"]))
    return (math.log(1e-4) / math.log(fb) + 2) * min(0.24, cfg["delay"]) if fb > 1e-5 else 2 * cfg["delay"]


# ---- the clean chain: for the game's new music, nothing of the browser's ----------------------------------------
CLEAN_MASTER = 0.9
HALL_SECONDS = 1.6
_HALL: np.ndarray | None = None


def hall() -> np.ndarray:
    """The hall's impulse response, left and right: decaying noise from a seeded source, darkening as it dies."""
    global _HALL
    if _HALL is None:
        n = int(HALL_SECONDS * SR)
        t = np.arange(n) / SR
        sides = []
        for seed in (4101, 4102):
            x = instruments.Rng(seed).white(n) * np.exp(-t / 0.33)
            x[:int(0.012 * SR)] = 0.0                                   # a short gap before the first reflection
            spec = np.fft.rfft(x)
            f = np.fft.rfftfreq(n, 1 / SR)
            x = np.fft.irfft(spec / (1 + (f / 4500) ** 2) * (f / (f + 180)), n)   # no rumble, soft top
            sides.append(x / np.sqrt((x ** 2).sum()))
        _HALL = np.stack(sides)
    return _HALL


def reverb(x: np.ndarray, loop: bool = False) -> np.ndarray:
    """The hall applied to a stereo bus. With `loop` the bus is one pass of a loop and the result is what the hall
    sounds like once the loop has been round: its tail wraps into its start."""
    h = hall()
    n = x.shape[1]
    if not np.any(x):
        return np.zeros_like(x)
    out = []
    for c in (0, 1):
        if loop:
            wrapped = np.zeros(n)
            for b in range(0, h.shape[1], n):
                part = h[c, b:b + n]
                wrapped[:len(part)] += part
            out.append(np.fft.irfft(np.fft.rfft(x[c]) * np.fft.rfft(wrapped), n))
        else:
            size = 1 << int(math.ceil(math.log2(n + h.shape[1])))
            out.append(np.fft.irfft(np.fft.rfft(x[c], size) * np.fft.rfft(h[c], size), size)[:n])
    return np.stack(out)


def duck_curve(frames: int, kicks: list[float], release: float = 0.12, attack: float = 0.006) -> np.ndarray:
    """How far a ducked track is pushed down at each sample, 0 (not at all) to 1 (fully): it drops as each kick
    lands and comes back over `release` seconds."""
    span = int((attack + release * 6) * SR)
    t = np.arange(span) / SR
    shape = np.where(t < attack, t / attack, np.exp(-(t - attack) / release))
    out = np.zeros(frames)
    for k in kicks:
        a = int(round(k * SR))
        if 0 <= a < frames:
            e = min(frames, a + span)
            out[a:e] = np.maximum(out[a:e], shape[:e - a])
    return out


def chain_clean(dry: np.ndarray, send: np.ndarray, verb: np.ndarray, echo_cfg: dict | None = None,
                loop_frames: int | None = None) -> np.ndarray:
    """Buses to finished stereo with no filter and no compressor: the echo, the hall, a master volume. With
    `loop_frames` the result is one seamless loop of that length."""
    cfg = {**DEFAULT_ECHO, **(echo_cfg or {})}
    if loop_frames is None:
        return (dry + echo(send, cfg) + reverb(verb)) * CLEAN_MASTER

    def fold(x: np.ndarray) -> np.ndarray:
        out = np.zeros((2, loop_frames))
        for b in range(0, x.shape[1], loop_frames):
            part = x[:, b:b + loop_frames]
            out[:, :part.shape[1]] += part
        return out

    d, s, v = fold(dry), fold(send), fold(verb)
    wet = echo(np.concatenate([s, s], axis=1), cfg)[:, loop_frames:]
    return (d + wet + reverb(v, loop=True)) * CLEAN_MASTER
