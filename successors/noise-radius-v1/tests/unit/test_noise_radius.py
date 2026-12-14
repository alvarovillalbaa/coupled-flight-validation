"""T1 analytic algebra and T2 invented noisy thermal/wire controls."""
import copy
from fractions import Fraction as Q
from functools import lru_cache
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(HERE))
import record
import inverse
import audit
import study

I = record.IV.I


def protocol():
    return record.load(HERE/'protocol.json')


@lru_cache(maxsize=1)
def fixture():
    parameters = tuple(map(Q, [2, 3, 1, 1, 1, 1]))
    p = record.load(record.PARENT/'protocol.json')
    values = audit.LEGACY.independent_readings(parameters, p)
    return parameters, values


@lru_cache(maxsize=1)
def good():
    _, y = fixture()
    result = inverse.finite(y, Q(1, 1000), Q(1), Q(1, 10**18), protocol())
    assert result['status'] == 'CERTIFIED_CONDITIONAL_ENCLOSURE'
    return result


class LinearControls(unittest.TestCase):
    def test_exact_solve_and_adjugate_agree(self):
        A = [[Q(v) for v in row] for row in [[3, 1, 0], [1, 4, 1], [0, 1, 2]]]
        b = [Q(1), Q(2), Q(3)]
        x = inverse.solve_exact(A, b)
        R = audit.exact_inverse(A)
        self.assertEqual(x, [sum(R[i][j]*b[j] for j in range(3)) for i in range(3)])
        self.assertEqual([sum(A[i][j]*x[j] for j in range(3)) for i in range(3)], b)

    def test_preconditioning_certifies_naive_determinant_zero_box(self):
        d, e = Q(1, 10**8), Q(1, 10**14)
        A = [[Q(v) for v in row] for row in [[1, 1, 1], [1, 1+d, 1], [1, 1, 1+d]]]
        truth = [Q(1), Q(2), Q(3)]
        H = [[I(v-e, v+e) for v in row] for row in A]
        rhs = [sum(A[i][j]*truth[j] for j in range(3)) for i in range(3)]
        b = [I(v-e, v+e) for v in rhs]
        self.assertLessEqual(record.IV.det(H).lo, 0)
        x, proof = inverse.verified_solve(H, b)
        self.assertTrue(all(v.contains(t) for v, t in zip(x, truth, strict=True)))
        audit.linear(H, b, record.pack(proof), [v.pair() for v in x])

    def test_optimistic_linear_radius_refuses(self):
        A = [[I(2) if i == j else I(0) for j in range(3)] for i in range(3)]
        b = [I(1, 2), I(2, 3), I(3, 4)]
        x, proof = inverse.verified_solve(A, b)
        fake = record.pack(proof)
        fake['radii'][0] = '0'
        with self.assertRaises(AssertionError):
            audit.linear(A, b, fake, [v.pair() for v in x])

    def test_singular_midpoint_refuses(self):
        with self.assertRaises(ArithmeticError):
            inverse.verified_solve([[I(1) for _ in range(3)] for _ in range(3)], [I(1)]*3)

    def test_noncontractive_family_refuses(self):
        A = [[I(-1, 3) if i == j else I(0) for j in range(3)] for i in range(3)]
        with self.assertRaisesRegex(ArithmeticError, 'CONTRACTION'):
            inverse.verified_solve(A, [I(1)]*3)

    def test_midpoint_positive_does_not_replace_family_regularity(self):
        A = [[I(-1, 3) if i == j else I(0) for j in range(3)] for i in range(3)]
        certificate = {'center': ['0']*3, 'radii': ['100']*3, 'contraction_upper': '2'}
        with self.assertRaises(AssertionError):
            audit.linear(A, [I(1)]*3, certificate, [['-100', '100']]*3)


class RootAndThermalControls(unittest.TestCase):
    def test_positive_noise_root_families_need_not_be_point_width(self):
        delta = Q(1, 10**8)
        coefficients = [I(v-delta, v+delta) for v in [-Q(3, 32), Q(11, 16), -Q(3, 2)]]
        roots, stops = inverse.roots(coefficients, protocol())
        self.assertTrue(any(v.hi-v.lo > Q(1, 2**112) for v in roots))
        self.assertIn('SIGN_STAGNATION', stops)
        for index, (root, expected) in enumerate(zip(roots, [Q(1, 4), Q(1, 2), Q(3, 4)], strict=True)):
            self.assertTrue(root.contains(expected))
            left = record.IV.evaluate(coefficients+[I(1)], root.lo)
            right = record.IV.evaluate(coefficients+[I(1)], root.hi)
            self.assertTrue(left.hi < 0 < right.lo if index % 2 == 0 else left.lo > 0 > right.hi)

    def test_invalid_root_configuration_refuses(self):
        with self.assertRaises(ArithmeticError):
            inverse.roots([I(1), I(0), I(0)], protocol())

    def test_positive_error_inverse_contains_invented_truth(self):
        result = good()
        parameters, y = fixture()
        self.assertTrue(audit.certificate(y, Q(1, 1000), Q(1), Q(1, 10**18), result))
        self.assertTrue(all(Q(a) <= x <= Q(b) for (a, b), x in zip(result['parameters'].values(), [dict(zip(record.NAMES, parameters))[n] for n in result['parameters']], strict=True)))

    def test_doubled_box_has_declared_width_guard(self):
        _, y = fixture()
        accepted, result, width = inverse.trial(y, Q(1, 1000), Q(1), Q(1, 2*10**18), protocol())
        self.assertTrue(accepted)
        self.assertEqual(record.digest(result), record.digest(good()))
        self.assertLessEqual(width, Q(1, 100))

    def test_radius_search_accepts_positive_epsilon_without_truth_input(self):
        _, y = fixture()
        result = study.radius(y, protocol())
        self.assertEqual(result['status'], 'CERTIFIED_POSITIVE_UNIFORM_RADIUS')
        self.assertGreater(Q(result['epsilon_K']), 0)
        self.assertEqual(Q(result['data_box_halfwidth_K']), 2*Q(result['epsilon_K']))
        self.assertLessEqual(len(result['trials']), 17)
        if result['adjacent_larger'] is not None:
            self.assertFalse(result['adjacent_larger']['accepted'])
            self.assertEqual(result['adjacent_larger']['halving_exponent'], result['halving_exponent']-1)

    def test_too_short_radius_search_retains_unresolved(self):
        _, y = fixture()
        p = protocol()
        p['maximum_halving_exponent'] = 0
        result = study.radius(y, p)
        self.assertEqual(result['status'], 'UNRESOLVED_RADIUS_CAP')
        self.assertIsNone(result['accepted'])

    def test_invalid_reading_count_heat_time_error_refuses(self):
        _, y = fixture()
        for values, q, dt, error in [(y[:-1], Q(1), Q(1), Q(0)), (y, Q(0), Q(1), Q(0)),
                                      (y, Q(1), Q(0), Q(0)), (y, Q(1), Q(1), Q(-1))]:
            with self.assertRaises(ValueError):
                inverse.finite(values, q, dt, error, protocol())

    def test_unknown_initial_state_constant_response_remains_unresolved(self):
        result = inverse.finite([(Q(2), Q(2))]*7, Q(1), Q(1), Q(0), protocol())
        self.assertEqual(result['status'], 'NUMERICALLY_UNRESOLVED')

    def test_constant_readout_offset_preserves_positive_membership(self):
        parameters, y = fixture()
        shifted = [(a+100, b+100) for a, b in y]
        result = inverse.finite(shifted, Q(1, 1000), Q(1), Q(1, 10**18), protocol())
        self.assertEqual(result['status'], 'CERTIFIED_CONDITIONAL_ENCLOSURE')
        self.assertTrue(all(Q(a) <= value <= Q(b) for name, value in zip(record.NAMES, parameters, strict=True)
                            for a, b in [result['parameters'][name]]))

    def test_known_heat_and_reading_scaling_preserves_positive_membership(self):
        parameters, y = fixture()
        scaled = [(7*a, 7*b) for a, b in y]
        result = inverse.finite(scaled, Q(7, 1000), Q(1), Q(7, 10**18), protocol())
        self.assertEqual(result['status'], 'CERTIFIED_CONDITIONAL_ENCLOSURE')
        self.assertTrue(all(Q(a) <= value <= Q(b) for name, value in zip(record.NAMES, parameters, strict=True)
                            for a, b in [result['parameters'][name]]))

    def test_forged_root_sign_certificate_refuses(self):
        result = copy.deepcopy(good())
        result['roots'][0][0] = '0'
        _, y = fixture()
        with self.assertRaises(AssertionError):
            audit.certificate(y, Q(1, 1000), Q(1), Q(1, 10**18), result)

    def test_forged_parameter_box_refuses(self):
        result = copy.deepcopy(good())
        result['parameters']['Cc'] = ['1', '1']
        _, y = fixture()
        with self.assertRaises(AssertionError):
            audit.certificate(y, Q(1, 1000), Q(1), Q(1, 10**18), result)

    def test_unknown_numerical_refusal_refuses(self):
        _, y = fixture()
        result = inverse.finite(y, Q(1, 1000), Q(1), Q(1), protocol())
        result['reason'] = 'PHYSICALLY_IMPOSSIBLE'
        with self.assertRaises(AssertionError):
            audit.certificate(y, Q(1, 1000), Q(1), Q(1), result)


if __name__ == '__main__':
    unittest.main()
