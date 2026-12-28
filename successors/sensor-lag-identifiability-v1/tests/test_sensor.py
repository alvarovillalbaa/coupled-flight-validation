from copy import deepcopy
from decimal import localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import common
import model
import audit

TRIADS=[('separated',['1/1000','1/100','1/10']),('partly_close',['1/1000','1/500','1/50']),('repeated',['1/1000','1/1000','1/100'])]

def fixture(index=0):
    name,values=TRIADS[index];poles=list(map(Q,values));slots=common.unpack(common.pack(model.candidates(poles,5)))
    unique=[c for c in slots if c['status']=='COMPATIBLE' and c['duplicate_of'] is None]
    return {'id':name,'poles':values},{'id':name,'poles_s_inv':poles,'h_W_K':Q(5),'inverse_slots':slots,
        'distinct_parameter_triples':len(unique),'exact_tau_conditioned_candidates':{str(c['tau_s']):[v['id'] for v in unique if v['tau_s']==c['tau_s']] for c in unique}}

class InverseTests(unittest.TestCase):
    def test_six_triples_are_admissible(self):
        definition,row=fixture();unique,_=audit.inverse(definition,row);self.assertEqual(len(unique),6)

    def test_close_assignment_is_negative(self):
        definition,row=fixture(1);unique,_=audit.inverse(definition,row)
        self.assertEqual(len(unique),4);self.assertEqual(sum(c['status']=='NO_REAL_CAPACITY' for c in row['inverse_slots']),2)

    def test_repeated_poles_are_not_new_parameters(self):
        definition,row=fixture(2);unique,_=audit.inverse(definition,row)
        self.assertEqual(len(unique),2);self.assertEqual(sum(c['duplicate_of'] is not None for c in row['inverse_slots']),2)

    def test_known_tau_still_has_two_capacities(self):
        _,row=fixture();self.assertEqual(sorted(map(len,row['exact_tau_conditioned_candidates'].values())),[2,2,2])

    def test_sqrt_certificate_contains_irrational_root(self):
        lo,hi=model.sqrt_bracket(Q(2));self.assertLess(lo*lo,2);self.assertGreater(hi*hi,2);self.assertLessEqual(hi-lo,Q(1,2**80))

    def test_exact_root_is_singleton(self):self.assertEqual(model.sqrt_bracket(Q(9,4)),(Q(3,2),Q(3,2)))

    def test_negative_sqrt_denied(self):
        with self.assertRaises(ValueError):model.sqrt_bracket(-1)

    def test_nonpositive_pole_denied(self):
        with self.assertRaises(ValueError):model.candidates([0,1,2],5)

    def test_forged_conductance_rejected(self):
        definition,row=fixture();row['inverse_slots'][0]['parameters']['conductance_W_K']['rational']+=1
        with self.assertRaises(AssertionError):audit.inverse(definition,row)

    def test_incomplete_assignment_rejected(self):
        definition,row=fixture();row['inverse_slots'].pop()
        with self.assertRaises(AssertionError):audit.inverse(definition,row)

    def test_missing_duplicate_rejected(self):
        definition,row=fixture(2);row['inverse_slots'][2]['duplicate_of']=None
        with self.assertRaises(AssertionError):audit.inverse(definition,row)

    def test_wrong_sqrt_bounds_rejected(self):
        definition,row=fixture();row['inverse_slots'][0]['certificate']['sqrt_interval']=[Q(0),Q(0)]
        with self.assertRaises(AssertionError):audit.inverse(definition,row)

class ResponseTests(unittest.TestCase):
    def test_step_and_ramp_start_at_zero(self):
        with localcontext(audit.CONTEXT):
            for _,poles in TRIADS:self.assertEqual(audit.observed_integrals(list(map(Q,poles)),0,5),(0,0))

    def test_repeated_pole_late_gain(self):
        with localcontext(audit.CONTEXT):
            step,_=audit.observed_integrals([Q('0.001'),Q('0.001'),Q('0.01')],100000,5)
            self.assertLess(abs(step-audit.D('0.2')),audit.D('1e-38'))

    def test_distinct_pole_late_gain(self):
        with localcontext(audit.CONTEXT):
            step,_=audit.observed_integrals([Q('0.001'),Q('0.01'),Q('0.1')],100000,5)
            self.assertLess(abs(step-audit.D('0.2')),audit.D('1e-40'))

    def test_sensor_does_not_enter_heat_ledger(self):
        a=model.rhs([2.,1.,0.,0.],100.,1800.,12.,5.,1.)
        b=model.rhs([2.,1.,100.,0.],100.,1800.,12.,5.,1000.)
        self.assertEqual(a[:2]+a[3:],b[:2]+b[3:]);self.assertNotEqual(a[2],b[2])

    def test_three_state_rk4_matches_independent_convolution(self):
        _,row=fixture();c=row['inverse_slots'][0];run=model.trajectory(c,5,'pulse',.125)
        with localcontext(audit.CONTEXT):
            for sample in run['trace']:
                expected=audit.response(row['poles_s_inv'],row['poles_s_inv'][1:],sample[0],5,'pulse')[0]
                self.assertLess(abs(audit.D.from_float(sample[3])-expected),audit.D('1e-7'))
        self.assertLess(run['balance_relative'],1e-11)

    def test_unregistered_step_denied(self):
        _,row=fixture()
        with self.assertRaises(ValueError):model.trajectory(row['inverse_slots'][0],5,'step',.1)

    def test_duplicate_trace_denied(self):
        _,row=fixture(2)
        with self.assertRaises(ValueError):model.trajectory(row['inverse_slots'][2],5,'step',.125)

    def test_context_is_private(self):
        with localcontext() as context:
            context.prec=6
            with localcontext(audit.CONTEXT):step,_=audit.observed_integrals([Q('0.001'),Q('0.01'),Q('0.1')],120,5)
        self.assertGreater(len(str(step)),50)

    def test_duplicate_json_key_denied(self):
        with self.assertRaises(ValueError):common.pairs([('a',1),('a',2)])

if __name__=='__main__':unittest.main()
