from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from check_long_horizon import independent
from inputs import AMBIGUOUS, FINITE, OPEN
from positive_step import gap, step
from study import bath_threshold, classify, core_gain


P = {'uniformization_bits':80,'uniformization_degree':16,'largest_doubling_horizon_s':1024}
TEST_MODEL = (Q(1),)*6
ALTERED_H = (*TEST_MODEL[:-1],Q(2))


class LongHorizonTests(unittest.TestCase):
    def test_directed_step_against_signed_method(self):
        verify = independent()
        for t in (0,1,10,100):
            lo,hi = step(TEST_MODEL,t,80,16)
            a,b = verify.independent_response(TEST_MODEL,Q(t),96,16)[-1]
            self.assertLessEqual(max(lo,a),min(hi,b))

    def test_strict_bath_threshold(self):
        self.assertEqual(classify((Q(1,2),)*2,Q(1),Q(1,4)),AMBIGUOUS)
        self.assertEqual(classify((Q(1,2),)*2,Q(1),Q(1,5)),FINITE)
        proof = bath_threshold(TEST_MODEL,ALTERED_H,Q(1,4),P)
        lo,hi = proof['time_bracket_s']
        self.assertEqual(hi-lo,1)
        self.assertLessEqual(gap(TEST_MODEL,ALTERED_H,lo,P)[1],Q(1,4))
        self.assertGreater(gap(TEST_MODEL,ALTERED_H,hi,P)[0],Q(1,4))

    def test_core_interval_retains_inconclusive_middle(self):
        lo,hi = core_gain(TEST_MODEL,Q(2),16)
        self.assertEqual(lo,Q(1,12))
        self.assertLess(lo,hi)
        self.assertEqual(classify((lo,hi),Q(1),hi/2),AMBIGUOUS)
        self.assertEqual(classify((lo,hi),Q(1),lo/4),FINITE)
        self.assertEqual(classify((lo,hi),Q(1),(lo+hi)/4),OPEN)
