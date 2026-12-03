"""The sample bank: the seeded source, the synthesis helpers, BRR and the 27 instruments of
docs/designs/phase-b.md (sections 2.1, 2.2 and 2.6)."""
import math
import sys
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/audio"))
import instruments as ins

# name: (f0, loop, seconds, the envelope values that are not the defaults)
TABLE = {
    "sq12": (440, True, 0.25, {}), "sq25": (440, True, 0.25, {}), "sq50": (440, True, 0.25, {}),
    "saw": (440, True, 0.25, {}), "sine": (440, True, 0.25, {}), "noise": (1000, True, 0.5, {"a": 0.001, "r": 0.02}),
    "lead": (440, True, 1, {"a": 0.01, "d": 0.4, "s": 0.75, "r": 0.1}),
    "brass": (220, True, 1, {"a": 0.06, "d": 0.4, "s": 0.7, "r": 0.15}),
    "strings": (220, True, 1, {"a": 0.3, "r": 0.5}), "choir": (220, True, 1, {"a": 0.35, "r": 0.5}),
    "hoover": (110, True, 1, {"a": 0.01, "d": 0.5, "s": 0.8, "r": 0.2}),
    "reese": (110, True, 1, {"a": 0.004, "d": 0.25, "s": 0.8, "r": 0.05}),
    "sub": (110, True, 0.5, {"a": 0.005, "r": 0.06}), "organ": (220, True, 0.5, {"a": 0.002, "d": 0.2, "s": 0.35, "r": 0.06}),
    "piano": (262, False, 2, {"r": 0.2}), "epiano": (262, False, 2, {"r": 0.25}), "bell": (523, False, 2, {"r": 0.5}),
    "orch": (131, False, 0.9, {"r": 0.3}), "timp": (87, False, 2, {"r": 0.5}),
    "kick": (440, False, 0.4, {}), "snare": (440, False, 0.3, {}), "hat": (440, False, 0.1, {}),
    "ohat": (440, False, 0.45, {}), "crash": (440, False, 1.5, {}), "ride": (440, False, 1, {}),
    "clap": (440, False, 0.3, {}), "boom": (440, False, 1.8, {}),
}


# The second group, made for the new songs: name: (f0, loop, seconds).
RAVE = {"subdeep": (54, True, 0.5), "bassroll": (55, False, 0.7), "stabmaj": (131, False, 0.9), "stabmin": (131, False, 0.9),
        "bkick": (440, False, 0.36), "bsnare": (440, False, 0.34), "bhat": (440, False, 0.08), "bohat": (440, False, 0.4),
        "tom": (110, False, 0.45), "pianobright": (262, False, 1.6)}


class Source(unittest.TestCase):
    def test_seed_one_gives_the_documented_numbers(self) -> None:
        r = ins.Rng(1)
        self.assertEqual([r.next(), r.next(), r.next()], [270369, 67634689, 2647435461])

    def test_seed_zero_is_replaced_by_one(self) -> None:
        self.assertEqual(ins.Rng(0).next(), 270369)

    def test_white_draws_the_same_numbers_as_random(self) -> None:
        a, b = ins.Rng(7), ins.Rng(7)
        noise = a.white(5)
        self.assertTrue(np.allclose(noise, [b.random() * 2 - 1 for _ in range(5)]))
        self.assertEqual(a.state, b.state)
        self.assertTrue((noise >= -1).all() and (noise < 1).all())


class Helpers(unittest.TestCase):
    def test_rounding_is_javascripts(self) -> None:
        self.assertEqual([ins.js_round(x) for x in (0.5, 1.5, 2.5, -0.5, 2.4)], [1, 2, 3, 0, 2])

    def test_lengths_are_whole_brr_blocks(self) -> None:
        self.assertEqual([ins.length(t) for t in (0.25, 0.03, 0.01, 0.9, 1.8)], [8000, 960, 320, 28800, 57600])

    def test_harmonic_lists(self) -> None:
        self.assertEqual(ins.saw(3), [1, 0.5, 1 / 3])
        self.assertTrue(np.allclose(ins.pulse(0.5, 4), [1, 0, -1 / 3, 0], atol=1e-12))

    def test_a_cycle_is_2048_points_and_a_wrap_point(self) -> None:
        c = ins.cycle([1.0])
        self.assertEqual(len(c), 2049)
        self.assertAlmostEqual(c[512], 1.0)
        self.assertEqual(c[2048], c[0])

    def test_an_oscillator_plays_whole_cycles_over_a_loop(self) -> None:
        d = ins.add_osc(ins.buf(0.25), ins.SINE, 440, 1)
        self.assertAlmostEqual(d[0], 0.0)
        step = d[1] - d[0]
        self.assertAlmostEqual(d[0] - d[-1], step, places=6)   # the last sample leads into the first

    def test_a_partial_decays_and_can_sag(self) -> None:
        d = ins.add_partial(np.zeros(3200), 100, 1, 0.01)
        self.assertLess(np.abs(d[1600:]).max(), 0.01)
        sagging = ins.add_partial(np.zeros(3200), 100, 1, 1, drop=1.0, drop_t=0.01)
        plain = ins.add_partial(np.zeros(3200), 100, 1, 1)
        self.assertGreater(np.sum(np.diff(np.sign(sagging[:320])) != 0), np.sum(np.diff(np.sign(plain[:320])) != 0))

    def test_filters_pass_and_stop(self) -> None:
        t = np.arange(8000) / ins.SR
        low, high = np.sin(2 * math.pi * 100 * t), np.sin(2 * math.pi * 8000 * t)
        self.assertGreater(np.abs(ins.biquad(low, "lp", 1000)[4000:]).max(), 0.9)
        self.assertLess(np.abs(ins.biquad(high, "lp", 1000)[4000:]).max(), 0.05)
        self.assertLess(np.abs(ins.biquad(low, "hp", 3000)[4000:]).max(), 0.05)
        self.assertGreater(np.abs(ins.biquad(high, "hp", 3000)[4000:]).max(), 0.9)

    def test_a_looped_filter_starts_settled(self) -> None:
        d = ins.add_osc(ins.buf(0.25), ins.cycle(ins.saw(15)), 440, 1)
        once, settled = ins.biquad(d, "lp", 800), ins.biquad(d, "lp", 800, loop=True)
        self.assertGreater(abs(once[0] - once[-1]), abs(settled[0] - settled[-1]) * 2)


class Brr(unittest.TestCase):
    def test_silence_stays_silence(self) -> None:
        self.assertEqual(np.abs(ins.brr(np.zeros(64))).max(), 0.0)

    def test_a_sine_comes_back_within_the_formats_error(self) -> None:
        x = 0.9 * np.sin(2 * math.pi * 440 * np.arange(3200) / ins.SR)
        y = ins.brr(x)
        self.assertEqual(len(y), len(x))
        noise = y - x * 32767 / 32768
        self.assertGreater(10 * math.log10((x ** 2).mean() / (noise ** 2).mean()), 30)

    def test_the_output_never_leaves_16_bits(self) -> None:
        y = ins.brr(ins.Rng(3).white(1600))
        self.assertLessEqual(np.abs(y).max(), 1.0)


class Bank(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bank = ins.bank()

    def test_the_27_instruments_match_the_plan(self) -> None:
        self.assertEqual(tuple(self.bank), ins.NAMES)
        self.assertEqual(len(ins.LEGACY), 27)
        self.assertEqual(set(TABLE), set(ins.LEGACY))
        for name, (f0, loop, seconds, env) in TABLE.items():
            inst = self.bank[name]
            self.assertEqual((inst.f0, inst.loop, len(inst.data)), (f0, loop, ins.length(seconds)), name)
            self.assertEqual(inst.env, {**ins.DEFAULT_ENV, **env}, name)

    def test_the_second_group_matches_its_table_and_repeats(self) -> None:
        self.assertEqual(ins.NAMES, ins.LEGACY + ins.RAVE)
        self.assertEqual(set(RAVE), set(ins.RAVE))
        again = ins.build_rave()
        for name, (f0, loop, seconds) in RAVE.items():
            inst = self.bank[name]
            self.assertEqual((inst.f0, inst.loop, len(inst.data)), (f0, loop, ins.length(seconds)), name)
            self.assertTrue(np.array_equal(inst.data, again[name].data), name)

    def test_the_stabs_differ_only_in_their_third(self) -> None:
        self.assertFalse(np.array_equal(self.bank["stabmaj"].data, self.bank["stabmin"].data))

    def test_every_sample_is_loud_but_not_clipped(self) -> None:
        for name, inst in self.bank.items():
            peak = float(np.abs(inst.data).max())
            self.assertTrue(0.5 < peak <= 1.0, f"{name}: peak {peak}")

    def test_a_looped_samples_end_leads_into_its_start(self) -> None:
        for name, inst in self.bank.items():
            if inst.loop and name != "noise":
                step = float(np.abs(np.diff(inst.data)).max())
                self.assertLessEqual(abs(inst.data[0] - inst.data[-1]), step * 1.5, name)

    def test_the_bank_repeats(self) -> None:
        first, second = ins.build(upto="lead"), ins.build(upto="lead")
        self.assertEqual(list(first), list(ins.NAMES[:7]))
        for name in first:
            self.assertTrue(np.array_equal(first[name].data, second[name].data), name)
            self.assertTrue(np.array_equal(first[name].data, self.bank[name].data), f"{name}: the cached bank differs")

    def test_another_seed_changes_only_what_is_random(self) -> None:
        other = ins.build(seed=5, upto="noise")
        self.assertTrue(np.array_equal(other["saw"].data, self.bank["saw"].data))
        self.assertFalse(np.array_equal(other["noise"].data, self.bank["noise"].data))


if __name__ == "__main__":
    unittest.main()
