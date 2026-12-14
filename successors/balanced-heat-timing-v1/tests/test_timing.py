"""Focused checks of the proposal and proof boundary."""

from fractions import Fraction as Q
from math import isclose
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from proposal import spectrum
from window import bracket, magnitude


class TimingTests(unittest.TestCase):
    def test_sensor_spectrum_retains_weight_and_initial_slope(self):
        model = (Q(25), Q(900), Q(9, 2), Q(1, 10), Q(3, 10), Q(28, 5))
        terms = spectrum(model)
        self.assertTrue(all(rate > 0 and weight > 0 for rate, weight in terms))
        self.assertTrue(isclose(sum(w for _, w in terms), 1/float(model[2]), abs_tol=1e-13))
        self.assertTrue(isclose(sum(r*w for r, w in terms), float(model[4]/model[2]**2), abs_tol=1e-13))

    def test_decay_curvature_cap(self):
        self.assertEqual(magnitude(Q(10), Q(5), Q(0)), Q(1, 20))
        self.assertEqual(magnitude(Q(10), Q(5), Q(100)), Q(1, 1000))

    def test_wrong_proposal_cannot_move_a_certified_endpoint(self):
        self.assertEqual(bracket(10, 0, 100, lambda t: (0, 12), lambda t: [t, t]),
                         ([10, 11], [10, 10], [11, 11], []))

    def test_indeterminate_integer_is_preserved(self):
        def probe(time):
            return [time-1, time+1] if time == 10 else [time, time]
        self.assertEqual(bracket(10, 0, 100, lambda t: (0, t), probe),
                         ([9, 11], [9, 9], [11, 11], [10]))
