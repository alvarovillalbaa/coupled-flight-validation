import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import unittest
from fractions import Fraction as Q
import record
from interval import I,det,solve,poly,evaluate,logarithm
from inverse import cauer,finite,roots
from forward import readings

class InverseTests(unittest.TestCase):
    def setUp(self): self.protocol=record.load(record.HERE/'protocol.json')
    def test_exact_cauer(self):
        p=tuple(map(Q,[1,1,1,1,1,1])); B=list(map(Q,[2,4,1])); D=list(map(Q,[1,5,5,1]))
        self.assertEqual(cauer(B,D),p)
        for a in [Q(2),Q(1,7)]: self.assertEqual(cauer([a*x for x in B],[a*x for x in D]),p)
    def test_rational_prony(self):
        z=list(map(Q,['1/4','1/2','3/4'])); w=list(map(Q,[1,2,3]))
        m=[sum(a*b**j for a,b in zip(w,z)) for j in range(6)]
        H=[[I(m[i+j]) for j in range(3)] for i in range(3)]
        expected=Q(1)
        for v in w: expected*=v
        for i in range(3):
            for j in range(i): expected*=(z[i]-z[j])**2
        self.assertTrue(det(H).contains(expected))
        c=solve(H,[-I(v) for v in m[3:]]); r=roots(c)
        for a,b in zip(r,z): self.assertTrue(a.contains(b))
    def test_physical_blind_inverse(self):
        p=tuple(map(Q,[1,1,1,1,1,1])); y=readings(p,self.protocol)
        r=finite(y,Q('1/1000'),Q(1))
        self.assertEqual(r['status'],'CERTIFIED_CONDITIONAL_ENCLOSURE')
        for n,x in zip(record.NAMES,p): self.assertTrue(I(*map(Q,r['parameters'][n])).contains(x))
    def test_authored_slow_network(self):
        p=tuple(map(Q,['450','1350','9/2','6','3/25','28/5']))
        r=finite(readings(p,self.protocol),Q('1/1000'),Q(1))
        self.assertEqual(r['status'],'CERTIFIED_CONDITIONAL_ENCLOSURE')
        for n,x in zip(record.NAMES,p): self.assertTrue(I(*map(Q,r['parameters'][n])).contains(x))
    def test_constant_offset(self):
        y=readings(tuple(map(Q,[1]*6)),self.protocol); a=finite(y,Q('1/1000'),Q(1))
        self.assertEqual(a,finite([(l+7,h+7) for l,h in y],Q('1/1000'),Q(1)))
    def test_constant_unknown_initial_state_refused(self):
        # Different capacities/k, same g/h, both initially at the post-step steady state.
        q=Q('1/1000'); p=(Q(1),)*6; other=tuple(map(Q,[2,3,4,5,1,1]))
        self.assertNotEqual(p,other)
        for v in [p,other]:
            steady=(q/v[5],q/v[5],q*(1/v[5]+1/v[4]))
            self.assertEqual(steady,(q,q,2*q))
        self.assertEqual(finite([(2*q,2*q)]*7,q,Q(1))['reason'],'HANKEL_POSITIVITY_UNRESOLVED')
    def test_noisy_refusal(self):
        y=readings(tuple(map(Q,[1]*6)),self.protocol)
        self.assertEqual(finite(y,Q('1/1000'),Q(1),Q(1))['status'],'NUMERICALLY_UNRESOLVED')
    def test_input_validation(self):
        for n,q,t,b in [(6,1,1,0),(7,0,1,0),(7,1,0,0),(7,1,1,-1)]:
            with self.assertRaises(ValueError): finite([(Q(0),Q(0))]*n,Q(q),Q(t),Q(b))
    def test_log_bounds(self):
        self.assertTrue(logarithm(Q(1)).contains(0))
        self.assertLess(logarithm(Q(1,2)).hi,0)
        self.assertTrue((logarithm(Q(2))+logarithm(Q(1,2))).contains(0))
    def test_divisor_refusal(self):
        with self.assertRaises(ArithmeticError): I(1)/I(-1,1)
    def test_independent_authored_certificate(self):
        import audit
        p=tuple(map(Q,[1]*6)); y=readings(p,self.protocol)
        for (a,b),(l,h) in zip(y,audit.independent_readings(p,self.protocol),strict=True): self.assertTrue(a<=l<=h<=b)
        r=finite(y,Q('1/1000'),Q(1))
        self.assertEqual(audit.certificate(y,Q('1/1000'),Q(1),Q(0),r),1)
        B,D=audit.transfers(p); self.assertEqual(audit.exact_extract(B,D),p)
    def test_independent_scalar_exponential(self):
        import audit
        a,b=audit.exp_negative(Q(0)); self.assertTrue(a<=1<=b)
        a,b=audit.exp_negative(Q(1)); self.assertTrue(Q(367,1000)<a<=b<Q(369,1000))
    def test_duplicate_keys_refused(self):
        with self.assertRaises(ValueError): record.decode('{"a":1,"a":2}')
    def test_cohort_shape_and_roles(self):
        p=record.parent(); self.assertEqual(len(p['responses']),1328)
        self.assertEqual(sum(v['parameters_identical'] for v in p['pairs']),720)

if __name__=='__main__': unittest.main()
