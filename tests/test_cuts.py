import unittest

import numpy as np

from glitch.cuts import GAP, HOLD, KINDS, plan_cuts, plan_moments
from glitch.sound import RATE, build_track, energy


class CutsTest(unittest.TestCase):
    def test_cuts_respect_the_limits(self):
        for seed in range(20):
            cuts = plan_cuts(30, np.random.default_rng(seed))
            self.assertGreater(len(cuts), 15)
            last = 0.0
            for cut in cuts:
                self.assertGreaterEqual(cut.start - last, GAP[0])
                self.assertLessEqual(cut.end - cut.start, HOLD[1])
                self.assertLessEqual(cut.end, 30)
                last = cut.end

    def test_moments_never_look_ahead(self):
        rng = np.random.default_rng(1)
        cuts = plan_cuts(60, rng)
        moments = plan_moments(cuts, 30, rng, 18)
        self.assertEqual({moment.kind for moment in moments.values()}, set(KINDS))
        self.assertTrue(all(-18 <= moment.offset <= 0 for moment in moments.values()))
        inside = sum(round(cut.end * 30) - round(cut.start * 30) for cut in cuts)
        self.assertEqual(len(moments), inside)

    def test_each_cut_has_a_beep(self):
        cuts = plan_cuts(10, np.random.default_rng(2))
        track = build_track(cuts, 10)
        self.assertEqual(len(track), 10 * RATE)
        for cut in cuts:
            start = round(cut.start * RATE)
            self.assertGreater(np.abs(track[start : start + RATE // 10]).max(), 0.2)
        first = round(cuts[0].start * RATE)
        self.assertEqual(np.abs(track[:first]).max(), 0)

    def test_energy_follows_the_volume(self):
        time = np.arange(4 * RATE) / RATE
        music = np.sin(2 * np.pi * 220 * time) * (time > 2)
        levels = energy(music, 4, 30)
        self.assertEqual(len(levels), 120)
        self.assertLess(levels[:55].max(), 0.05)
        self.assertGreater(levels[80:].min(), 0.8)


if __name__ == "__main__":
    unittest.main()
