"""Authored derivative/operator controls,not measured thermal response."""
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]));import model;import audit

P=dict(zip(model.NAMES,map(Q,[2,3,5,7,11]),strict=True))
TWIN={'Cc':P['Cm'],'Cs':P['Cs'],'Cm':P['Cc'],'k':P['g'],'g':P['k']}
EQUAL={'Cc':Q(2),'Cs':Q(3),'Cm':Q(4),'k':Q(1),'g':Q(2)}
OTHER={'Cc':Q(3),'Cs':Q(3),'Cm':Q(3),'k':Q(3,2),'g':Q(3,2)}
def jet(p=P,h0=Q(2),h1=Q(3),q=Q(1)):return model.state_jets(p,h0,h1,q,6)[0]
def frame():return {'case_id':'toy','source_parameters':P,'candidates':[P,TWIN],'surface_capacity_from_parent_inverse_J_K':P['Cs'],'cooling_W_K':[Q(2),Q(3)],'parent_inverse_status':'TWO_CANDIDATES'}


class SwitchControls(unittest.TestCase):
    def test_01_output_continuity(self):self.assertEqual(jet()[0],Q(1,2))
    def test_02_first_derivative_continuity(self):self.assertEqual(jet()[1],0)
    def test_03_curvature_jump(self):self.assertEqual(jet()[2],Q(-11,30))
    def test_04_twins_differ_after_switch(self):self.assertNotEqual(jet()[2],jet(TWIN)[2])
    def test_05_zero_heat_has_no_signal(self):self.assertEqual(jet(q=Q(0)),[Q(0)]*7)
    def test_06_no_cooling_change_is_steady(self):self.assertEqual(jet(h1=Q(2))[1:],[Q(0)]*6)
    def test_07_continuum_jets_equal(self):self.assertEqual(jet(EQUAL),jet(OTHER))
    def test_08_twins_constant_transfer_equal(self):self.assertEqual([r[:2] for r in model.signature(P)],[r[:2] for r in model.signature(TWIN)])
    def test_09_derivative_cooling_term_changes(self):self.assertNotEqual(model.signature(P)[0][2],model.signature(TWIN)[0][2])
    def test_10_continuum_full_operator_equal(self):self.assertEqual(model.signature(EQUAL),model.signature(OTHER))
    def test_11_selector_uses_jump_only(self):self.assertEqual(model.slot(frame(),'forward',Q(1),6)['selected_candidate_indices'],[0])
    def test_12_private_feature_refused(self):
        payload=model.slot(frame(),'forward',Q(1),6)['selector_features'];payload['source_parameters']=P
        with self.assertRaises(ValueError):model.select(payload)
    def test_13_heat_scaling(self):self.assertEqual(jet(q=Q(3)),[3*x for x in jet()])
    def test_14_reverse_changes_jump_sign(self):self.assertGreater(jet(h0=Q(3),h1=Q(2))[2],0)
    def test_15_energy_identities(self):self.assertEqual(model.state_jets(P,Q(2),Q(3),Q(1),6)[1],6)
    def test_16_nonpositive_capacity_refused(self):
        bad=dict(P,Cs=Q(0))
        with self.assertRaises(ValueError):jet(bad)
    def test_17_negative_heat_refused(self):
        with self.assertRaises(ValueError):jet(q=Q(-1))
    def test_18_nonpositive_cooling_refused(self):
        with self.assertRaises(ValueError):jet(h1=Q(0))
    def test_19_empty_candidate_set_refused(self):
        payload=model.slot(frame(),'forward',Q(1),6)['selector_features'];payload['sensor_branch_time_candidates_s']=[]
        with self.assertRaises(ValueError):model.select(payload)
    def test_20_independent_scalar_recurrence(self):self.assertEqual(jet(),audit.jets(P,Q(2),Q(3),Q(1),6));self.assertEqual(audit.sig(P),model.signature(P))


if __name__=='__main__':unittest.main()
