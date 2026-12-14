from decimal import localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import audit
import model
import numeric


def network(Cc=2, Cs=3, Cm=1, k=1, g=2):
    return dict(zip(['Cc', 'Cs', 'Cm', 'k', 'g'], map(Q, [Cc, Cs, Cm, k, g])))


class RampControls(unittest.TestCase):
    def setUp(self):
        self.p = network()
        self.twins = [self.p, network(Cc=1, Cm=2, k=2, g=1)]
        self.h0, self.h1 = Q(1), Q(2)
        self.clock = model.clock(self.twins, self.h0, self.h1)

    def test_clock_order_invariance(self):
        self.assertEqual(self.clock, model.clock(list(reversed(self.twins)), self.h0, self.h1))

    def test_independent_clock_formula(self):
        self.assertEqual(self.clock, audit.reference_clock(self.twins, self.h0, self.h1))

    def test_capacity_time_scale(self):
        ps = [dict(p, **{k: 7 * p[k] for k in ['Cc', 'Cs', 'Cm']}) for p in self.twins]
        self.assertEqual(model.clock(ps, self.h0, self.h1), 7 * self.clock)

    def test_normalized_capacity_invariance(self):
        p = dict(self.p, **{k: 7 * self.p[k] for k in ['Cc', 'Cs', 'Cm']})
        first, _ = model.trajectory(self.p, self.h0, self.h1, self.clock, Q(1))
        second, _ = model.trajectory(p, self.h0, self.h1, self.clock * 7, Q(1))
        self.assertEqual(first, second)

    def test_steady_readout_contains_exact_one(self):
        values, checks = model.trajectory(self.p, Q(1), Q(1), self.clock, Q(1))
        self.assertEqual(checks, 80)
        self.assertTrue(all(lo <= 1 <= hi for lo, hi in values))

    def test_scalar_agrees_with_every_ramp(self):
        for rise in [Q(1, 4), Q(1), Q(2)]:
            outer, _ = model.trajectory(self.p, self.h0, self.h1, self.clock, rise)
            with localcontext() as ctx:
                ctx.prec = 100
                independent = audit.scalar_trajectory(self.p, self.h0, self.h1, self.clock, rise)
                self.assertTrue(all(audit.decimal(Q(lo)) <= x <= audit.decimal(Q(hi)) for x, (lo, hi) in zip(independent, outer)))

    def test_pair_has_nonzero_finite_gap(self):
        differences, _ = model.difference(self.twins, self.h0, self.h1, self.clock, Q(1), Q(1))
        self.assertGreater(model.gap(differences)[0], 0)

    def test_reverse_ramp_scalar_agrees(self):
        clock = model.clock(self.twins, self.h1, self.h0)
        outer, _ = model.trajectory(self.p, self.h1, self.h0, clock, Q(1, 4))
        with localcontext() as ctx:
            ctx.prec = 100
            reference = audit.scalar_trajectory(self.p, self.h1, self.h0, clock, Q(1, 4))
            self.assertTrue(all(audit.decimal(Q(lo)) <= x <= audit.decimal(Q(hi)) for x, (lo, hi) in zip(reference, outer)))

    def test_equal_time_alias_scalar_exact(self):
        first = network(Cc=1, Cm=2, k=1, g=2)
        second = network(Cc=2, Cm=1, k=2, g=1)
        clock = model.clock([first, second], self.h0, self.h1)
        with localcontext() as ctx:
            ctx.prec = 100
            self.assertEqual(audit.scalar_trajectory(first, self.h0, self.h1, clock, Q(1)), audit.scalar_trajectory(second, self.h0, self.h1, clock, Q(1)))

    def test_zero_alias_overlaps_even_zero_allowance(self):
        self.assertEqual(model.noise([Q(0), Q(0)], ['0', '1/10000']), ['OVERLAP', 'OVERLAP'])

    def test_no_pair_stays_not_applicable(self):
        self.assertEqual(model.noise(None, ['0', '1/10000']), ['NO_PAIR', 'NO_PAIR'])

    def test_closed_box_touching_counts_as_overlap(self):
        self.assertEqual(model.noise([Q(1), Q(1)], ['1/2']), ['OVERLAP'])

    def test_strict_disjointness(self):
        self.assertEqual(model.noise([Q(1), Q(2)], ['1/4']), ['DISJOINT'])

    def test_uncertain_threshold_not_promoted(self):
        self.assertEqual(model.noise([Q(1), Q(2)], ['3/4']), ['UNRESOLVED_ARITHMETIC'])

    def test_supremum_of_selected_absolute_gaps(self):
        self.assertEqual(model.gap([[Q(-3), Q(-2)], [Q(-1), Q(1)], [Q(2), Q(4)]]), [Q(2), Q(4)])

    def test_quantization_is_outward(self):
        interval = numeric.point(Q(1, 3))
        lo, hi = numeric.quantize(interval)
        self.assertLessEqual(lo, Q(1, 3))
        self.assertGreaterEqual(hi, Q(1, 3))

    def test_wrong_rise_refused(self):
        with self.assertRaises(ValueError):
            model.trajectory(self.p, self.h0, self.h1, self.clock, Q(3))

    def test_zero_cooling_refused(self):
        with self.assertRaises(ValueError):
            model.clock(self.twins, Q(0), self.h1)

    def test_negative_capacity_refused(self):
        with self.assertRaises(ValueError):
            model.clock([network(Cc=-1)], self.h0, self.h1)

    def test_invalid_generator_norm_refused(self):
        with self.assertRaises(AssertionError):
            model.trajectory(self.p, self.h0, self.h1, Q(100), Q(1))


if __name__ == '__main__':
    unittest.main()
