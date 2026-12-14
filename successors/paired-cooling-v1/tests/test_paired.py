"""Exposed exact thermal/intervention and algebraic refusal controls."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import records
import poly
import kernel
import audit


class PairedControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.system = (Q(2), Q(3), Q(4), Q(5)); cls.h1, cls.h2 = Q(7), Q(11)
        cls.p1 = kernel.transfer(*cls.system, cls.h1); cls.p2 = kernel.transfer(*cls.system, cls.h2)

    def test_state_determinant(self):
        self.assertEqual(audit.forward(*self.system, self.h1), self.p1)

    def test_transfer_constants(self):
        self.assertEqual(self.p1, [Q(7), Q(87, 2), Q(44), Q(15, 2)])

    def test_DC_normalization(self):
        self.assertEqual(self.p1[0], self.h1); self.assertEqual(self.p2[0], self.h2)

    def test_shared_cubic(self):
        self.assertEqual(self.p1[3], self.p2[3])

    def test_exact_four_parameter_inverse(self):
        r = kernel.recover(self.h1, self.p1, self.h2, self.p2)
        self.assertEqual(r['status'], 'EXACT_MODEL_UNIQUE')
        self.assertEqual([Q(r['parameters'][k]) for k in ('core_capacity_J_K_exact', 'surface_capacity_J_K_exact', 'conductance_W_K_exact', 'sensor_tau_s_exact')], list(self.system))

    def test_no_fixed_split(self):
        r = kernel.recover(self.h1, self.p1, self.h2, self.p2)
        self.assertEqual(Q(r['parameters']['core_fraction_exact']), Q(2, 5))

    def test_condition_order_invariance(self):
        self.assertEqual(kernel.recover(self.h1, self.p1, self.h2, self.p2), kernel.recover(self.h2, self.p2, self.h1, self.p1))

    def test_common_factor(self):
        c = kernel.recover(self.h1, self.p1, self.h2, self.p2)['certificate']
        self.assertEqual(c['common_factor_coefficients_exact'], ['1', '5'])

    def test_factor_divisions(self):
        c = kernel.recover(self.h1, self.p1, self.h2, self.p2)['certificate']
        self.assertEqual(c['Q_quotient_exact'], ['1', '1/2']); self.assertEqual(c['R_quotient_exact'], ['5', '3/2'])
        self.assertEqual(c['Q_remainder_exact'], c['R_remainder_exact'])

    def test_negative_nondegeneracy(self):
        c = kernel.recover(self.h1, self.p1, self.h2, self.p2)['certificate']
        self.assertEqual(c['negative_nondegeneracy_B_exact'], '-1')

    def test_double_Q_factor(self):
        system = (*self.system[:3], Q(1, 2)); p1 = kernel.transfer(*system, self.h1); p2 = kernel.transfer(*system, self.h2)
        r = kernel.recover(self.h1, p1, self.h2, p2); self.assertEqual(Q(r['parameters']['sensor_tau_s_exact']), Q(1, 2))

    def test_double_R_factor(self):
        system = (*self.system[:3], Q(3, 10)); p1 = kernel.transfer(*system, self.h1); p2 = kernel.transfer(*system, self.h2)
        r = kernel.recover(self.h1, p1, self.h2, p2); self.assertEqual(Q(r['parameters']['sensor_tau_s_exact']), Q(3, 10))

    def test_same_cooling_uninformative(self):
        r = kernel.recover(self.h1, self.p1, self.h1, self.p1)
        self.assertEqual(r['status'], 'INSUFFICIENT_DISTINCT_COOLING'); self.assertIsNone(r['parameters']); self.assertIsNone(r['certificate'])

    def test_same_cooling_inconsistent(self):
        p = self.p1.copy(); p[1] += 1
        self.assertEqual(kernel.recover(self.h1, self.p1, self.h1, p)['reason'], 'SAME_COOLING_DIFFERENT_TRANSFER')

    def test_independent_leading_coefficient_noise(self):
        for delta in (Q(-1, 1000000), Q(1, 1000000), Q(-1, 1000), Q(1, 1000)):
            p = self.p2.copy(); p[3] *= 1+delta; r = kernel.recover(self.h1, self.p1, self.h2, p)
            self.assertEqual(r['status'], 'PAIR_OUTSIDE_MODEL'); self.assertIsNone(r['parameters'])

    def test_unknown_gain_not_silently_normalized(self):
        p = [2*x for x in self.p2]
        self.assertEqual(kernel.recover(self.h1, self.p1, self.h2, p)['reason'], 'DC_NORMALIZATION_MISMATCH')

    def test_small_cooling_difference_amplification(self):
        h2 = self.h1*Q(101, 100); p2 = kernel.transfer(*self.system, h2)
        self.assertEqual(kernel.recover(self.h1, self.p1, h2, p2)['certificate']['cooling_difference_amplification_exact'], '201')

    def test_double_cooling_amplification(self):
        h2 = self.h1*2; p2 = kernel.transfer(*self.system, h2)
        self.assertEqual(kernel.recover(self.h1, self.p1, h2, p2)['certificate']['cooling_difference_amplification_exact'], '3')

    def test_positive_cancellation_indicators(self):
        c = kernel.recover(self.h1, self.p1, self.h2, self.p2)['certificate']
        self.assertGreaterEqual(Q(c['tau_numerator_cancellation_indicator_exact']), 1); self.assertGreaterEqual(Q(c['tau_denominator_cancellation_indicator_exact']), 1)

    def test_missing_cubic_rejected(self):
        with self.assertRaises(ValueError):
            kernel.recover(self.h1, self.p1[:-1], self.h2, self.p2)

    def test_nonpositive_model(self):
        for system in ((0, 3, 4, 5, 7), (2, 0, 4, 5, 7), (2, 3, -4, 5, 7), (2, 3, 4, 0, 7), (2, 3, 4, 5, 0)):
            with self.assertRaises(ValueError):
                kernel.transfer(*system)

    def test_polynomial_exact_division(self):
        self.assertEqual(poly.divide([1, 3, 2], [1, 1]), ([Q(1), Q(2)], []))

    def test_polynomial_remainder(self):
        self.assertEqual(poly.divide([1, 0, 1], [1, 1]), ([Q(-1), Q(1)], [Q(2)]))

    def test_polynomial_GCD_multiplicity(self):
        self.assertEqual(poly.gcd([1, 2, 1], [1, 3, 2]), [Q(1), Q(1)])

    def test_polynomial_no_common_factor(self):
        self.assertEqual(poly.gcd([1, 0, 1], [1, 1]), [Q(1)])

    def test_polynomial_zero_divisor(self):
        with self.assertRaises(ValueError):
            poly.divide([1], [0])

    def test_strict_exclusive_records(self):
        with tempfile.TemporaryDirectory(prefix='ae06-paired-') as temporary:
            p = Path(temporary)/'one.json'; records.write(p, {'q': '1/3'}); self.assertEqual(records.load(p), {'q': '1/3'})
            with self.assertRaises(FileExistsError):
                records.write(p, {})
            for text in ('{"q":1,"q":2}', '{"q":NaN}'):
                p = Path(temporary)/'bad.json'; p.write_text(text)
                with self.assertRaises(ValueError):
                    records.load(p)


if __name__ == '__main__':
    unittest.main()
