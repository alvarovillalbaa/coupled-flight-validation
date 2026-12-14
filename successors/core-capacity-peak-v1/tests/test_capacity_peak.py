from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from check_peak import signed_observations
from peak import first_time, mode_bracket, observations, peak_bounds
from sources import check_long_horizon


def fixture(t):
    q = t*(8-t)
    derivative = 8-2*t
    return (q,q),(derivative,derivative)


class CorePeakTests(unittest.TestCase):
    def test_brackets_grid_aligned_maximum(self):
        mode = mode_bracket(fixture,4,64)
        self.assertEqual(mode,(Q(63,16),Q(65,16)))
        peak,switch = peak_bounds(fixture,mode)
        self.assertLessEqual(peak[0],16)
        self.assertGreaterEqual(peak[1],16)
        proof = first_time(Q(26),fixture,mode,peak,switch,8)
        self.assertEqual(proof['time_bracket_s'],[7,8])
        self.assertIsNotNone(proof['upper_time_switch_lag_s'])

    def test_constant_step_is_selected_before_mode(self):
        mode = mode_bracket(fixture,4,64)
        peak,switch = peak_bounds(fixture,mode)
        proof = first_time(Q(10),fixture,mode,peak,switch,8)
        self.assertEqual(proof['time_bracket_s'],[1,2])
        self.assertIsNone(proof['upper_time_switch_lag_s'])

    def test_impulse_matches_independent_sensor_balance(self):
        p = {'primary_bits':80,'primary_degree':16,'smallest_reported_interval_bits':68,
             'independent_bits':96,'independent_degree':16}
        model = (Q(1),)*6
        alt = (Q(2),*model[1:])
        fast = observations(p,model,alt)
        slow = signed_observations(p,model,alt,check_long_horizon.independent())
        for t in (0,Q(1,16),1,12,100):
            for a,b in zip(fast(t),slow(t),strict=True):
                self.assertLessEqual(max(a[0],b[0]),min(a[1],b[1]))
