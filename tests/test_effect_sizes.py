import random
import unittest

from .scripts import script

effects = script("effect_sizes")


class PairedIntervalTests(unittest.TestCase):
    def test_no_change_gives_an_interval_around_zero(self):
        d, lo, hi = effects.paired_difference(72, 0, 0, 28)
        self.assertEqual(d, 0)
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)

    def test_more_disagreement_means_a_wider_interval(self):
        narrow = effects.paired_difference(70, 2, 2, 26)
        wide = effects.paired_difference(60, 12, 12, 16)
        self.assertLess(narrow[2] - narrow[1], wide[2] - wide[1])

    def test_a_clear_effect_excludes_zero(self):
        self.assertGreater(effects.paired_difference(71, 25, 1, 3)[1], 0)  # 27B L4: +25/-1

    def test_coverage_in_data_shaped_like_ours(self):
        """n = 100, 72% right, 3% of tasks change, true difference +2 points."""
        rng, trials, hits, truth = random.Random(1), 1500, 0, 0.02
        cells = (0.705, 0.025, 0.005, 0.265)  # both, only new, only old, neither
        for _ in range(trials):
            counts = [0, 0, 0, 0]
            for _ in range(100):
                r, i = rng.random(), 0
                while r > cells[i] and i < 3:
                    r -= cells[i]
                    i += 1
                counts[i] += 1
            _, lo, hi = effects.paired_difference(*counts)
            hits += lo <= truth <= hi
        self.assertGreaterEqual(hits / trials, 0.94)
