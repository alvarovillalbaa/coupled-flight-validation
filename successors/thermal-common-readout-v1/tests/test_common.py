import sys
import unittest
from fractions import Fraction as Q
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_common import catalogue, summarize


class CommonReadoutTests(unittest.TestCase):
    def test_deadline_includes_all_inter_block_waits(self):
        plan = {"block_durations_s": [8, 12], "wait_in_block_lengths": [0, 1], "per_run_deadline_s": 56}
        self.assertEqual(catalogue(plan, 2), [
            {"block_s": 8, "wait_s": 0, "end_s": 32},
            {"block_s": 8, "wait_s": 8, "end_s": 56},
            {"block_s": 12, "wait_s": 0, "end_s": 48},
        ])
        self.assertEqual(catalogue(plan, 3), [{"block_s": 8, "wait_s": 0, "end_s": 40}])

    def test_two_runs_cover_complementary_pairs_and_ignore_exact_equality(self):
        schedules = [{"end_s": 20}, {"end_s": 10}, {"end_s": 30}]
        rows = [(0, [(3,4), (0,0), (1,2)]), (1, [(1,1), (4,4), (2,2)])]
        summary = summarize(schedules, rows, Q(1), [1,2])
        one = summary["by_schedule_budget"]["1"]
        two = summary["by_schedule_budget"]["2"]
        self.assertEqual(one["coverage"]["schedule_indices"], (1,))
        self.assertEqual(one["coverage"]["optimal_interval"], [1,2])
        self.assertEqual(one["critical_halfwidth_K"]["schedule_indices"], (0,))
        self.assertEqual(one["critical_halfwidth_K"]["optimal_interval"], [1,2])
        self.assertEqual(two["coverage"]["schedule_indices"], (0,1))
        self.assertEqual(two["coverage"]["optimal_interval"], [2,2])
        self.assertEqual(two["critical_halfwidth_K"]["schedule_indices"], (0,1))
        self.assertEqual(two["critical_halfwidth_K"]["optimal_interval"], [3,4])


if __name__ == "__main__":
    unittest.main()
