from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import audit
import model
import numeric
import record
def exp1_box():
    term=Q(1); high=Q(1)
    for n in range(1,81): term*=-Q(1,n); high+=term
    return high-term/81,high
class FiniteHeat(unittest.TestCase):
    def setUp(self): self.p=tuple(map(Q,[1,1,1,1,1,1]))
    def test_zero_initial(self): self.assertEqual(numeric.response(self.p,Q(0)),((Q(0),Q(0)),)*3)
    def test_scalar_endpoint_difference(self):
        x=numeric.response(self.p,Q(1)); lo,hi=exp1_box(); self.assertLessEqual(x[2][0]-x[0][1],1-hi); self.assertGreaterEqual(x[2][1]-x[0][0],1-lo)
    def test_steady_state_bounds(self):
        x=numeric.response(self.p,Q(10000)); self.assertTrue(Q(2)-Q(3,10**12)<x[2][0]<=x[2][1]<=2)
    def test_uniformized_substochastic_entries(self):
        lo,hi=numeric.exponential(self.p,Q(1)); S=2**96
        self.assertTrue(all(0<=lo[i][j]<=hi[i][j]<=S for i in range(3) for j in range(3))); self.assertTrue(all(sum(row)<=S for row in lo))
    def test_capacity_clock_scaling(self): self.assertEqual(numeric.response(tuple(map(Q,[2,2,2,1,1,1])),Q(2)),numeric.response(self.p,Q(1)))
    def test_independent_enclosure(self):
        for p in [self.p,tuple(map(Q,['2','3','4','1/2','2','1/4']))]:
            for t in map(Q,['0','1/10','1','100']):
                a=numeric.response(p,t); b=audit.independent_response(p,t)
                self.assertTrue(all(lo<=x<=y<=hi for (lo,hi),(x,y) in zip(a,b)))
    def test_exact_cofactor_parity(self):
        p=tuple(map(Q,['2','3','4','1/2','2','1/4'])); self.assertEqual(model.transfer(p),audit.transfers(p))
    def test_polynomial_units_order(self): self.assertEqual(model.transfer(self.p),([Q(1),Q(5),Q(5),Q(1)],[Q(2),Q(4),Q(1)]))
    def test_DC_gain_identity(self):
        p=tuple(map(Q,['2','3','4','1/2','2','1/4'])); P,N=model.transfer(p); self.assertEqual(N[0]/P[0],1/p[5]+1/p[4])
    def test_DC_only_twin_control(self):
        a=tuple(map(Q,[1,3,4,1,1,1])); b=tuple(map(Q,[4,3,1,1,1,1])); Pa,Na=model.transfer(a); Pb,Nb=model.transfer(b)
        self.assertEqual(Pa,Pb); self.assertEqual(Na[0],Nb[0]); self.assertNotEqual(Na[2],Nb[2]); self.assertGreater(model.distance(numeric.response(a,Q(1))[2],numeric.response(b,Q(1))[2])[0],0)
    def test_distance_crosses_zero(self): self.assertEqual(model.distance([Q(1),Q(3)],[Q(2),Q(4)]),[Q(0),Q(3)])
    def test_distance_signed(self): self.assertEqual(model.distance([Q(1),Q(2)],[Q(4),Q(5)]),[Q(2),Q(4)])
    def test_inclusive_noise_boundary(self): self.assertEqual(model.decide(Q(0),Q(2),Q(1)),0); self.assertEqual(model.decide(Q(2),Q(3),Q(1)),2); self.assertEqual(model.decide(Q(3),Q(4),Q(1)),1)
    def test_zero_budget_is_not_alias(self): self.assertEqual(model.decide(Q(0),Q(1,10**12),Q(0)),2); self.assertEqual(model.decide(Q(0),Q(0),Q(0)),0)
    def test_heat_noise_common_scaling(self):
        for lo,hi,B in [(Q(0),Q(1),Q(1)),(Q(3),Q(4),Q(1)),(Q(1),Q(3),Q(1))]: self.assertEqual(model.decide(lo,hi,B),model.decide(lo*7,hi*7,B*7))
    def test_combined_max_inherits(self):
        intervals=[(Q(0),Q(1)),(Q(3),Q(4)),(Q(1),Q(3))]; self.assertEqual(model.decide(max(a for a,b in intervals),max(b for a,b in intervals),Q(1)),1)
    def test_invalid_model_and_time(self):
        with self.assertRaises(ValueError): numeric.response(self.p,Q(-1))
        with self.assertRaises(ValueError): numeric.response((Q(0),*self.p[1:]),Q(1))
    def test_even_positive_degree_required(self):
        with self.assertRaises(ValueError): numeric.exponential(self.p,Q(1),degree=19)
    def test_duplicate_json_refused(self):
        with self.assertRaises(ValueError): record.decode(b'{"x":1,"x":2}')
    def test_nonfinite_json_refused(self):
        with self.assertRaises(ValueError): record.decode(b'{"x":NaN}')
if __name__=='__main__': unittest.main()
