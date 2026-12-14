from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit_balance import integrate_holds
from balance import compensate, gain_interval, summarize, witness


def tent(t):
    value = max(Q(0), min(t, 4-t))
    return (value, value), None


class BalancedHeatTests(unittest.TestCase):
    def test_wait_moves_compensation_past_the_mode(self):
        start = {"time_bracket_s": [0, 1], "upper_time_switch_lag_s": None}
        result = witness(start, Q(1, 1000), Q(1, 2), tent, 8)
        self.assertEqual(result["holds_from_start_s_and_sign"], [(1,-1), (1,0), (1,1)])
        self.assertEqual(result["time_s"], 3)
        self.assertEqual(result["abs_sensor_port_heat_J"], Q(1, 500))
        self.assertEqual(result["terminal_gain_interval_K_per_W"], (2,2))

    def test_compensation_for_negative_parent_net(self):
        holds = compensate([(Q(3),-1), (Q(1),1)], 1)
        self.assertEqual(holds[0], (Q(2),1))
        self.assertEqual(sum(dt*s for dt,s in holds), 0)
        self.assertEqual(gain_interval(holds,tent), integrate_holds(holds,tent))

    def test_deadline_distinguishes_excluded_open_and_witnessed(self):
        row = {"budgets": [{"epsilon_K":"tiny","fail_through_s":1,"upper_witness":{"time_s":4,"wait_s":1}}]}
        case = summarize([row],[1,2,4])["tiny"]["deadlines"]
        self.assertEqual([case[str(t)][k] for t,k in ((1,"certified_excluded"), (2,"open"), (4,"certified_pass"))],
                         [1,1,1])
