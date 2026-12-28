"""Authored analytic controls, strict boundaries and certificate/source refusals."""
import copy
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

STAGE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(STAGE))
import record
import kernel
import audit


class ScaleControls(unittest.TestCase):
    def setUp(self):
        self.p = record.load(STAGE/'protocol.json')
        self.old = {'parameter_index': 0, 'parameters': {k: '1' for k in record.NAMES},
                    'observations_K': [[str(Q(j, 1000))]*2 for j in range(7)]}
        self.noise = {'radius': {'epsilon_K': '1/1000000000'}}
        self.row = kernel.card(self.old, self.noise, self.p)

    def test_exact_state_space_identity(self):
        theta = dict(zip(record.NAMES, map(Q, [2, 3, 5, 7, 11, 13])))
        A, b = kernel.dynamics(theta, Q(1, 1000))
        B, d = kernel.dynamics({k: Q(17, 13)*v for k, v in theta.items()}, Q(1, 1000))
        self.assertEqual(A, B)
        self.assertEqual(b, [Q(17, 13)*v for v in d])

    def test_known_heat_not_rescaled(self):
        t = {k: Q(1) for k in record.NAMES}
        _, b = kernel.dynamics(t, Q(1, 1000))
        _, bad = kernel.dynamics({k: 2*v for k, v in t.items()}, Q(2, 1000))
        self.assertEqual(b, bad)
        self.assertNotEqual(b, [2*v for v in bad])

    def test_sharp_infimum_strictly_unattained(self):
        M, delta = Q(3, 500), Q(1, 100)
        B = M/202
        for s in [Q(10101, 10000), Q(51, 50), Q(2)]:
            self.assertGreater(M*(s-1)/(2*s), B)
        self.assertEqual(M*delta/(2*(1+delta)), B)

    def test_equality_does_not_refute(self):
        t, y = kernel.admitted(self.old['parameters'], self.old['observations_K'])
        value = kernel.budget(t, y, Q(3, 500)/202, Q(1, 100))
        self.assertEqual(value['status'], 'NOT_REFUTED_BY_COMMON_SCALE')
        self.assertEqual(value['interval_scale_cap'], Q(101, 100))

    def test_just_above_barrier_refutes(self):
        t, y = kernel.admitted(self.old['parameters'], self.old['observations_K'])
        epsilon = Q(3, 500)/202+Q(1, 10**12)
        value = kernel.budget(t, y, epsilon, Q(1, 100))
        self.assertEqual(audit.response_pair(self.old, value, epsilon, Q(1, 100)), 7)

    def test_zero_noise_keeps_uniqueness_open(self):
        t, y = kernel.admitted(self.old['parameters'], self.old['observations_K'])
        self.assertEqual(kernel.budget(t, y, 0, Q(1, 100))['status'], 'NOT_REFUTED_BY_COMMON_SCALE')

    def test_uncapped_large_budget(self):
        t, y = kernel.admitted(self.old['parameters'], self.old['observations_K'])
        v = kernel.budget(t, y, Q(1), Q(1, 100))
        self.assertIsNone(v['interval_scale_cap'])
        self.assertEqual(v['scale'], Q(51, 50))

    def test_literal_interval_endpoints(self):
        old = copy.deepcopy(self.old)
        old['observations_K'] = [['0', '0']]+[[str(Q(j, 1000)), str(Q(j, 1000)+Q(1, 10**9))] for j in range(1, 7)]
        t, y = kernel.admitted(old['parameters'], old['observations_K'])
        v = kernel.budget(t, y, Q(1, 10000), Q(1, 100))
        self.assertEqual(audit.response_pair(old, v, Q(1, 10000), Q(1, 100)), 7)

    def test_complete_authored_card(self):
        self.assertEqual(audit.one(self.old, self.noise, record.pack(self.row), self.p), 14)

    def test_wrong_dimension_refused(self):
        with self.assertRaises(AssertionError):
            kernel.admitted(self.old['parameters'], self.old['observations_K'][:-1])

    def test_nonpositive_parameter_refused(self):
        self.old['parameters']['h'] = '0'
        with self.assertRaises(AssertionError):
            kernel.admitted(self.old['parameters'], self.old['observations_K'])

    def test_unknown_initial_state_refused(self):
        self.old['observations_K'][0] = ['1', '1']
        with self.assertRaises(AssertionError):
            kernel.admitted(self.old['parameters'], self.old['observations_K'])

    def test_negative_rise_refused(self):
        self.old['observations_K'][1] = ['-1', '0']
        with self.assertRaises(AssertionError):
            kernel.admitted(self.old['parameters'], self.old['observations_K'])

    def test_false_center_refused(self):
        fake = record.pack(self.row)
        fake['probe']['centers_K'][6] = '0'
        with self.assertRaises(AssertionError):
            audit.one(self.old, self.noise, fake, self.p)

    def test_exact_threshold_scale_refused(self):
        fake = record.pack(self.row)
        fake['probe']['scale'] = '101/100'
        with self.assertRaises(AssertionError):
            audit.one(self.old, self.noise, fake, self.p)

    def test_fixed_h_is_different_domain(self):
        fake = record.pack(self.row)
        fake['probe']['alternative_parameters']['h'] = '1'
        with self.assertRaises(AssertionError):
            audit.one(self.old, self.noise, fake, self.p)

    def test_optimistic_barrier_refused(self):
        fake = record.pack(self.row)
        fake['necessary_barrier_interval_K'][0] = '0'
        with self.assertRaises(AssertionError):
            audit.one(self.old, self.noise, fake, self.p)

    def test_false_identification_from_no_pair_refused(self):
        fake = record.pack(self.row)
        fake['fixed'][0]['status'] = 'IDENTIFIED'
        with self.assertRaises(AssertionError):
            audit.one(self.old, self.noise, fake, self.p)

    def test_sufficient_necessary_collision_refused(self):
        fake = record.pack(self.row)
        fake['old_sufficient_radius_K'] = fake['necessary_barrier_interval_K'][0]
        with self.assertRaises(AssertionError):
            audit.one(self.old, self.noise, fake, self.p)

    def test_duplicate_json_refused(self):
        with self.assertRaises(ValueError):
            record.decode('{"x":1,"x":2}')

    def test_nonfinite_json_refused(self):
        with self.assertRaises(ValueError):
            record.decode('{"x":NaN}')

    def test_path_escape_refused(self):
        with self.assertRaises(AssertionError):
            record.child(STAGE, '../noise-radius-v1/protocol.json')

    def test_parent_pin_mismatch_refused(self):
        with patch.object(record, 'sha', return_value='0'*64), self.assertRaises(AssertionError):
            record.source()

    def test_parent_pins_are_full_sha256(self):
        self.assertEqual(len(record.PINS), 3)
        for pin in record.PINS.values():
            self.assertEqual(len(pin), 64)
            self.assertEqual(int(pin, 16).bit_length() <= 256, True)


if __name__ == '__main__':
    unittest.main()
