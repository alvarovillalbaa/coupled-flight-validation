from decimal import localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import audit
import thermal


class ThermalInverseControls(unittest.TestCase):
    def setUp(self):
        self.p = thermal.card(1800, 12, 5)

    def test_native_anchor_partner(self):
        self.assertEqual(thermal.paired(self.p), (Q(450), Q(3, 4), Q(5)))

    def test_pair_is_involution(self):
        self.assertEqual(thermal.paired(thermal.paired(thermal.card(1800, Q(3003, 1000), 5))),
                         thermal.card(1800, Q(3003, 1000), 5))

    def test_native_transfer_values(self):
        self.assertEqual(thermal.transfer(self.p), (Q(64800), Q(2250), Q(5)))

    def test_surface_coefficients_match(self):
        self.assertEqual(thermal.transfer(self.p), audit.coefficients(thermal.paired(self.p)))

    def test_fold_is_same_parameter_control(self):
        p = thermal.card(1800, 3, 5)
        self.assertEqual(thermal.paired(p), p)

    def test_positive_domain_enforced(self):
        with self.assertRaises(ValueError): thermal.card(1800, 0, 5)

    def test_second_h_uses_same_pair(self):
        other = thermal.paired(self.p)
        first = thermal.transfer((self.p[0], self.p[1], Q(28, 5)))[1]
        second = thermal.transfer((other[0], other[1], Q(28, 5)))[1]
        self.assertEqual(second - first, 162)

    def test_two_cooling_conditions_recover_capacity_and_conductance(self):
        self.assertEqual(thermal.recover_two_cooling(2250, 2304, 5, Q(28, 5)), self.p[:2])

    def test_same_cooling_cannot_supply_intercept(self):
        with self.assertRaises(ValueError): thermal.recover_two_cooling(2250, 2250, 5, 5)

    def test_incompatible_second_coefficient_rejected(self):
        with self.assertRaises(ValueError): thermal.recover_two_cooling(2250, 1000, 5, Q(28, 5))

    def test_interval_contact_is_overlap(self):
        self.assertEqual(thermal.distinguish(Q(1), Q(3), Q(1, 2)), 'OVERLAP')

    def test_strict_interval_gap(self):
        self.assertEqual(thermal.distinguish(Q(1), Q(3), Q(49, 100)), 'DISJOINT')

    def test_fold_error_box_retains_nonreal_parameter_corners(self):
        result = thermal.sensitivity(thermal.card(1800, 3, 5), Q(28, 5), Q(1, 1000))
        self.assertEqual(result['surface_coefficient_box'], 'MIXED_REAL_ROOT_SUPPORT')
        self.assertEqual(result['core_slope'], 'SAME_PARAMETERS')

    def test_capacity_noise_amplification(self):
        result = thermal.sensitivity(self.p, Q(28, 5), Q(1, 100))
        self.assertEqual(result['two_h_capacity_interval_J_K'], ['1398', '2202'])

    def test_independent_budget_formula(self):
        self.assertEqual(thermal.sensitivity(self.p, Q(28, 5), Q(1, 1000)),
                         audit.budget_reference(self.p, Q(28, 5), Q(1, 1000)))

    def test_zero_heat_at_ramp_start_has_no_core_slope(self):
        for p in (self.p, thermal.paired(self.p)):
            self.assertEqual(thermal.rhs([0, 0, 0], 0, p), [0, 0, 0])

    def test_piecewise_heat_ledger(self):
        expected = {'step': 12000, 'pulse': 18000, 'ramp': 18000}
        for profile, total in expected.items():
            result = thermal.trajectory(self.p, profile, .5)
            self.assertEqual(result['input_J'], total)
            self.assertLess(result['balance_relative'], 1e-11)

    def test_independent_analytic_response(self):
        with localcontext() as context:
            context.prec = 80
            for p in (self.p, thermal.paired(self.p)):
                for profile in ('step', 'pulse', 'ramp'):
                    exact = audit.analytic(p, profile)
                    primary = thermal.trajectory(p, profile, .125)['trace']
                    for first, second in zip(primary, exact, strict=True):
                        for i in (1, 2): self.assertLess(abs(float(second[i]) - first[i]), 1e-7)

    def test_native_thermal_rates(self):
        count, difference = audit.native_rhs_probes([{'parameters_C_k_h': list(map(str, self.p)),
                'partner_C_k_h': list(map(str, thermal.paired(self.p)))}])
        self.assertEqual(count, 16)
        self.assertLessEqual(difference, 1e-12)


if __name__ == '__main__': unittest.main()
