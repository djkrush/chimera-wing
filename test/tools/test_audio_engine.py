"""The voice and the output chain of docs/designs/phase-b.md (sections 2.3 to 2.5). The numbers marked "Chrome"
were measured in headless Chrome with a sample whose value is its own index, so the output is the read position."""
import math
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
import engine
from instruments import Inst

ENV = {"a": 0.01, "d": 0.0, "s": 1.0, "sr": 0.0, "r": 0.1}
FLAT = {"a": 1e-9, "d": 0.0, "s": 1.0, "sr": 0.0, "r": 0.0}


def ramp() -> Inst:
    """A sample that reads back its own position, at the bank's 32 kHz."""
    return Inst(np.arange(32000, dtype=float), 100.0, False, FLAT)


class Envelope(unittest.TestCase):
    def test_attack_hold_release(self) -> None:
        t = np.array([-0.001, 0.0, 0.005, 0.01, 0.5, 1.0, 1.05, 1.1, 1.2])
        got = engine.envelope(t, 1.0, 0.8, ENV)
        self.assertTrue(np.allclose(got, [0, 0, 0.4, 0.8, 0.8, 0.8, 0.4, 0, 0]))

    def test_the_attack_is_at_most_half_the_note(self) -> None:
        self.assertAlmostEqual(float(engine.envelope(np.array([0.005]), 0.01, 1.0, ENV)[0]), 1.0)

    def test_decay_approaches_the_sustain_level(self) -> None:
        env = {**ENV, "d": 0.4, "s": 0.75}
        got = engine.envelope(np.array([0.01, 0.41, 10.0]), 20.0, 1.0, env)
        self.assertTrue(np.allclose(got, [1.0, 0.75 + 0.25 * math.exp(-1), 0.75], atol=1e-6))

    def test_release_starts_from_where_the_note_was(self) -> None:
        env = {**ENV, "d": 0.4, "s": 0.75}
        at_off = 0.75 + 0.25 * math.exp(-(1.0 - 0.01) / 0.4)
        got = engine.envelope(np.array([1.0, 1.05]), 1.0, 1.0, env)
        self.assertTrue(np.allclose(got, [at_off, at_off / 2]))

    def test_a_sustain_rate_fades_a_held_note(self) -> None:
        env = {**ENV, "d": 0.1, "s": 0.5, "sr": 1.0}
        ts = 0.01 + 0.3
        level = 0.5 + 0.5 * math.exp(-3)
        got = engine.envelope(np.array([ts, ts + 1.0]), 5.0, 1.0, env)
        self.assertTrue(np.allclose(got, [level, level * math.exp(-1)]))

    def test_swell_rises_over_the_whole_note(self) -> None:
        got = engine.swell(np.array([0.0, 0.5, 1.0, 1.015, 1.03]), 1.0, 0.4)
        self.assertTrue(np.allclose(got, [0.0001, 0.20005, 0.4, 0.2, 0.0], atol=1e-6))


class Pitch(unittest.TestCase):
    def test_a_slide_lands_on_its_target(self) -> None:
        r = engine.rate_at(np.array([0.0, 0.5, 1.0, 2.0]), 2.0, 1.0, 100.0, None, 0.08, 800.0, 0.0)
        self.assertTrue(np.allclose(r, [2.0, 4.0, 8.0, 8.0]))

    def test_a_bend_starts_off_pitch_and_arrives(self) -> None:
        r = engine.rate_at(np.array([0.0, 0.06, 0.12, 0.5]), 1.0, 1.0, 100.0, -12, 0.12, None, 0.0)
        self.assertTrue(np.allclose(r, [0.5, 0.5 * 2 ** 0.5, 1.0, 1.0]))

    def test_a_slide_follows_a_bend(self) -> None:
        r = engine.rate_at(np.array([0.1, 0.55, 1.0]), 1.0, 1.0, 100.0, 12, 0.1, 400.0, 0.0)
        self.assertTrue(np.allclose(r, [1.0, 2.0, 4.0]))

    def test_vibrato_starts_after_120_ms(self) -> None:
        quarter = 0.12 + 0.25 / engine.VIB_HZ
        r = engine.rate_at(np.array([0.1, quarter]), 2.0, 1.0, 100.0, None, 0.08, None, 0.01)
        self.assertTrue(np.allclose(r, [2.0, 2.02]))

    def test_before_the_first_block_boundary_the_rate_is_one(self) -> None:
        first = 0.001
        r = engine.rate_at(np.array([-0.001, 0.0005, first, 0.5005]), 2.0, 1.0, 100.0, None, 0.08, 800.0, 0.0, first)
        self.assertTrue(np.allclose(r, [1.0, 1.0, 2.0, 4.0]))   # the slide runs from the boundary to the note's end

    def test_a_note_on_a_block_boundary_matches_chrome(self) -> None:
        # Chrome: start 256, rate 0.5 sliding to 2 over 600 samples: steps 0.333333, then 0.448040, then 0.602226.
        y, first = engine.voice(ramp(), 50.0, 600 / engine.SR, 256.0, slide=200.0)
        self.assertEqual(first, 256)
        steps = np.diff(y)
        for frame, want in ((258, 0.333333), (385, 0.448040), (513, 0.602226)):
            self.assertAlmostEqual(float(steps[frame - 256]), want, places=4)

    def test_a_note_between_samples_matches_chrome(self) -> None:
        # Chrome: start 300.4: sample 301 reads 0.4, steps of 0.666667 (rate 1) to the boundary at 384, 0.333333 after.
        y, first = engine.voice(ramp(), 50.0, 0.1, 300.4)
        self.assertEqual(first, 301)
        self.assertAlmostEqual(float(y[0]), 0.4, places=6)
        self.assertAlmostEqual(float(y[383 - 301]), 55.06667, places=4)
        self.assertAlmostEqual(float(y[385 - 301]), 56.06667, places=4)

    def test_a_glide_starting_between_blocks_matches_chrome(self) -> None:
        # Chrome: start 300.4, rate 0.5 sliding to 2 over 600 samples: 0.333333 from 384, 0.470016 from 512,
        # 0.662735 from 640, 1.317688 from 896; a bend from 0.25 to 0.5 over 300 samples: 0.166668, then 0.251137.
        y, _ = engine.voice(ramp(), 50.0, 600 / engine.SR, 300.4, slide=200.0)
        steps = np.diff(y)
        for frame, want in ((385, 0.333333), (513, 0.470016), (641, 0.662735), (897, 1.317688)):
            self.assertAlmostEqual(float(steps[frame - 301]), want, places=4)
        y, _ = engine.voice(ramp(), 50.0, 0.1, 300.4, bend=-12, bend_t=300 / engine.SR)
        steps = np.diff(y)
        for frame, want in ((385, 0.166667), (513, 0.251137), (641, 0.333333)):
            self.assertAlmostEqual(float(steps[frame - 301]), want, places=4)

    def test_pitch_moves_in_steps_of_128(self) -> None:
        y, _ = engine.voice(ramp(), 50.0, 0.05, 0.0, slide=400.0)
        steps = np.diff(y[:1024])
        inside = np.abs(np.diff(steps))
        jumps = np.nonzero(inside > 1e-6)[0] + 1
        self.assertTrue(len(jumps) >= 6)
        self.assertTrue(all(j % 128 == 0 for j in jumps), jumps)

    def test_a_one_shot_sample_ends_and_a_loop_wraps(self) -> None:
        short = Inst(np.ones(320), 100.0, False, FLAT)
        y, _ = engine.voice(short, 100.0, 0.1, 0.0)
        self.assertEqual(float(y[470]), 1.0)
        self.assertEqual(float(np.abs(y[481:]).max()), 0.0)     # 320 samples at 32 kHz are 480 at 48 kHz
        looped = Inst(np.ones(320), 100.0, True, FLAT)
        y, _ = engine.voice(looped, 100.0, 0.1, 0.0)
        self.assertEqual(float(y[4000]), 1.0)


class Buses(unittest.TestCase):
    def test_no_pan_is_full_level_on_both_sides(self) -> None:
        self.assertEqual(engine.pan_gains(), (1.0, 1.0))

    def test_a_pan_is_equal_power(self) -> None:
        for pan in (-1, -0.35, 0.3, 1):
            left, right = engine.pan_gains(pan)
            self.assertAlmostEqual(left * left + right * right, 1.0)
        self.assertAlmostEqual(engine.pan_gains(1)[0], 0.0)
        self.assertAlmostEqual(engine.pan_gains(-1)[1], 0.0)
        self.assertEqual(engine.pan_gains(0.0, 0.3), engine.pan_gains(0.3))

    def test_a_panned_voice_on_a_panned_track(self) -> None:
        left, right = engine.pan_gains(0.3, 1.0)
        a, b = engine.pan_gains(0.3)
        self.assertAlmostEqual(left, 0.0)
        self.assertAlmostEqual(right, a + b)
        left, right = engine.pan_gains(0.3, -1.0)
        self.assertAlmostEqual(left, a + b)
        self.assertAlmostEqual(right, 0.0)

    def test_a_mix_adds_to_both_buses_and_cuts_at_its_end(self) -> None:
        mix = engine.Mix(10)
        mix.add(np.ones(8), 5, (0.5, 1.0), 0.5, 0.25)
        self.assertTrue(np.allclose(mix.dry[:, 5:], [[0.25] * 5, [0.5] * 5]))
        self.assertTrue(np.allclose(mix.send[1, 5:], 0.25))
        self.assertEqual(float(np.abs(mix.dry[:, :5]).max()), 0.0)


class Chain(unittest.TestCase):
    def test_the_low_pass_keeps_the_level_of_low_sound(self) -> None:
        self.assertAlmostEqual(float(engine.lowpass_response(3000, 1.0).sum()), 1.0, places=9)
        t = np.arange(4800) / engine.SR
        low = np.sin(2 * math.pi * 200 * t)
        high = np.sin(2 * math.pi * 20000 * t)
        self.assertAlmostEqual(float(np.abs(engine.lowpass(np.stack([low, low]), 12000, 0.5)[0, 2400:]).max()), 1.0, places=2)
        self.assertLess(float(np.abs(engine.lowpass(np.stack([high, high]), 12000, 0.5)[0, 2400:]).max()), 0.3)

    def test_the_echo_returns_after_the_delay_and_again_one_block_later_than_twice(self) -> None:
        send = np.zeros((2, 20000))
        send[:, 0] = 1.0
        wet = engine.echo(send, {"delay": 0.1, "fb": 0.5, "mix": 0.4, "tone": 3000})[0]
        self.assertEqual(float(np.abs(wet[:4800]).max()), 0.0)
        self.assertNotEqual(float(wet[4800]), 0.0)
        self.assertAlmostEqual(float(wet[4800:9000].sum()), 0.4, places=6)
        second = 4800 * 2 + engine.FEEDBACK_LAG
        self.assertLess(float(np.abs(wet[9000:second]).max()), 1e-9)
        self.assertAlmostEqual(float(wet[second:14000].sum()), 0.4 * 0.5, places=6)

    def test_the_compressor_leaves_quiet_sound_alone_but_for_its_fixed_gain(self) -> None:
        t = np.arange(9600) / engine.SR
        quiet = np.stack([0.05 * np.sin(2 * math.pi * 440 * t)] * 2)
        out = engine.compress(quiet)
        makeup = engine._CURVE.makeup
        self.assertTrue(1.03 < makeup < 1.07, makeup)   # about +0.4 dB at the game's settings
        self.assertTrue(np.allclose(out, quiet * makeup))

    def test_the_compressor_turns_loud_sound_down_and_lets_it_back_up(self) -> None:
        t = np.arange(96000) / engine.SR
        x = 0.9 * np.sin(2 * math.pi * 440 * t)
        x[48000:] *= 0.02
        out = engine.compress(np.stack([x, x]))[0]
        makeup = engine._CURVE.makeup
        self.assertLess(float(np.abs(out[24000:48000]).max()), 0.9 * makeup * 0.97)   # a 30 dB knee: gentle
        self.assertAlmostEqual(float(np.abs(out[90000:]).max()), 0.018 * makeup, places=3)

    def test_the_compressor_does_not_delay_the_sound(self) -> None:
        x = np.zeros((2, 4800))
        x[:, 1000] = 0.1
        self.assertEqual(int(np.argmax(np.abs(engine.compress(x)[0]))), 1000)

    def test_the_chain_is_echo_filter_compressor_master(self) -> None:
        t = np.arange(4800) / engine.SR
        dry = np.stack([0.05 * np.sin(2 * math.pi * 300 * t)] * 2)
        out = engine.chain(dry, np.zeros((2, 4800)))
        self.assertAlmostEqual(float(np.abs(out[0, 2400:]).max()), 0.05 * engine._CURVE.makeup * engine.MASTER, places=3)

    def test_a_loop_is_folded_and_settled(self) -> None:
        frames = 24000
        t = np.arange(frames + 6000) / engine.SR
        tone = 0.2 * np.sin(2 * math.pi * 200 * t) * np.minimum(1, (len(t) - np.arange(len(t))) / 6000)
        dry = np.stack([tone, tone])
        cfg = {"delay": 0.1, "fb": 0.5, "mix": 0.4, "tone": 3000}
        loop = engine.chain_loop(dry, dry * 0.5, frames, cfg)
        self.assertEqual(loop.shape, (2, frames))
        again = np.concatenate([loop, loop], axis=1)
        step = float(np.abs(np.diff(loop[0])).max())
        self.assertLessEqual(abs(float(again[0, frames] - again[0, frames - 1])), step)
        self.assertGreater(float(np.abs(loop[0, :2000]).max()), 0.05)    # the tail and the echo are in the start

    def test_the_echo_tail_grows_with_feedback(self) -> None:
        short = engine.echo_tail({"delay": 0.144, "fb": 0.1, "mix": 0.3})
        long = engine.echo_tail({"delay": 0.144, "fb": 0.5, "mix": 0.3})
        self.assertTrue(0.3 < short < long < 3.0)


if __name__ == "__main__":
    unittest.main()
