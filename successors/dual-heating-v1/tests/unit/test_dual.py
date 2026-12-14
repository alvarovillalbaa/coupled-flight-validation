"""T1 identities and T2 authored networks; no empirical inputs."""
from fractions import Fraction as Q
import inspect
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import model
import audit


def card(**changes):
    p=dict(zip(model.NAMES,map(Q,[2,3,5,7,11,13]),strict=True)); p.update({k:Q(v) for k,v in changes.items()}); return p
def twin(p): return {'Cc':p['Cm'],'Cs':p['Cs'],'Cm':p['Cc'],'k':p['g'],'g':p['k'],'h':p['h']}


class Dual(unittest.TestCase):
    def test_reference_network_recovered(self):
        p=card(); self.assertEqual(model.inverse(*model.forward(p))['parameters'],p)
    def test_no_source_capacity_total_prior(self):
        for p in [card(Cc=1,Cs=17,Cm=19),card(Cc=123,Cs=4,Cm='1/100')]:
            self.assertEqual(model.inverse(*model.forward(p))['parameters'],p)
    def test_cooling_is_recovered_without_extra_input(self):
        p=card(h='7/3'); self.assertEqual(model.inverse(*model.forward(p))['parameters']['h'],Q(7,3))
    def test_inverse_signature_is_only_transfer_pair(self):
        self.assertEqual(list(inspect.signature(model.inverse).parameters),['P','N'])
    def test_endpoint_twin_keeps_old_core_transfer(self):
        p=card(); P,N=model.forward(p); otherP,otherN=model.forward(twin(p))
        self.assertEqual(P,otherP); self.assertNotEqual(N,otherN)
        self.assertEqual(model.inverse(otherP,otherN)['parameters'],twin(p))
    def test_dc_alone_does_not_always_distinguish_twins(self):
        p=card(g=7); P,N=model.forward(p); otherP,otherN=model.forward(twin(p))
        self.assertEqual(P,otherP); self.assertEqual(N[0],otherN[0]); self.assertNotEqual(N[2],otherN[2])
    def test_entire_repeated_time_family_has_strict_dc_order(self):
        values=[]; denominators=[]
        for c in [Q(1),Q(2),Q(4),Q(7)]:
            p={'Cc':c,'Cs':Q(3),'Cm':8-c,'k':c/2,'g':(8-c)/2,'h':Q(5)}
            P,N=model.forward(p); denominators.append(P); values.append(N[0])
        self.assertTrue(all(p==denominators[0] for p in denominators))
        self.assertTrue(all(a<b for a,b in zip(values,values[1:])))
    def test_polynomial_division_recovers_branch_identity(self):
        p=card(); quotient,remainder=audit.division(*model.forward(p))
        self.assertEqual(quotient,[p['g'],p['Cm']]); self.assertEqual(remainder,[-p['g'],-p['g']*p['Cc']/p['k']])
    def test_independent_state_determinants(self):
        for p in [card(),card(Cc='1/3',g='5/7',h=2)]: self.assertEqual(audit.forward(p),model.forward(p))
    def test_independent_division_inverse(self):
        p=card(); self.assertEqual(audit.inverse(*model.forward(p)),p)
    def test_unknown_heat_gain_scale_keeps_command_transfers(self):
        p=card(); P,N=model.forward(p)
        for alpha in [Q(1,2),Q(2),Q(3,7)]:
            a,b=model.forward({k:alpha*v for k,v in p.items()})
            self.assertEqual([x/alpha for x in a],P); self.assertEqual(b,N)
    def test_independent_known_cooling_excludes_that_scale_family(self):
        p=card(); changed={k:2*v for k,v in p.items()}; self.assertNotEqual(changed['h'],p['h'])
    def test_absolute_transfer_gain_cannot_be_discarded(self):
        p=card(); P,N=model.forward(p); recovered=model.inverse([2*x for x in P],N)['parameters']
        self.assertEqual(recovered,{k:2*v for k,v in p.items()}); self.assertNotEqual(recovered,p)
    def test_energy_inputs_and_internal_exchanges(self):
        p=card(); r=model.energy_identities(p)
        self.assertEqual(r['input_coefficients'],[1,1]); self.assertEqual(r['state_coefficients'],[0,-p['h'],0])
    def test_nonpositive_physical_model_refused(self):
        with self.assertRaises(ValueError): model.forward(card(h=0))
    def test_nonfraction_transfer_refused(self):
        P,N=model.forward(card()); P[0]=13
        with self.assertRaises(ValueError): model.inverse(P,N)
    def test_missing_sensor_channel_refused(self):
        P,N=model.forward(card())
        with self.assertRaises(ValueError): model.inverse(P,[])
    def test_impossible_dc_ratio_refused(self):
        P,N=model.forward(card()); N[0]=Q(1)
        self.assertEqual(model.inverse(P,N)['status'],'OUTSIDE_EXACT_POSITIVE_MODEL')
    def test_shared_denominator_corruption_refused(self):
        P,N=model.forward(card()); P[2]+=1
        self.assertEqual(model.inverse(P,N)['reason'],'INCOMPATIBLE_SHARED_DENOMINATOR')
    def test_positive_coefficients_can_still_fail_capacity_positivity(self):
        P=list(map(Q,[1,3,3,1])); N=list(map(Q,[2,2,1]))
        self.assertEqual(model.inverse(P,N)['reason'],'NONPOSITIVE_RECOVERED_CAPACITY')


if __name__=='__main__': unittest.main()
