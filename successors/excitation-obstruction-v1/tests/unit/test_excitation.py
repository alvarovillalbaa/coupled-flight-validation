from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import audit
import record
import study


class ExcitationTests(unittest.TestCase):
    def test_impulse_powers_and_two_factorizations(self):
        theta = dict.fromkeys(record.NAMES,Q(1))
        expected = {'Cc':(4,Q(1,48)), 'h':(3,Q(1,6))}
        self.assertEqual(study.impulse(theta,Q(2)),expected)
        self.assertEqual(audit.path_factors(theta,Q(2)),expected)

    def test_zero_and_saturated_energy(self):
        self.assertEqual(study.moment_bound(Q(3),Q(0),Q(2),4),0)
        self.assertEqual(study.moment_bound(Q(3),Q(2),Q(0),4),0)
        self.assertEqual(study.moment_bound(Q(0),Q(2),Q(4),4),0)
        self.assertEqual(study.moment_bound(Q(3),Q(2),Q(6),4),Q(486,5))
        self.assertEqual(study.moment_bound(Q(3),Q(2),Q(10),4),Q(486,5))

    def test_early_signed_budget_envelope(self):
        for d in (3,4):
            early = study.moment_bound(Q(3),Q(2),Q(2),d)
            late = Q(2,d+1)
            self.assertGreater(early,late)
            self.assertEqual(early,2*(3**(d+1)-2**(d+1))*Q(1,d+1))
            for e in (Q(1,3),Q(7,2),Q(6),Q(9)):
                self.assertEqual(study.moment_bound(Q(3),Q(2),e,d),audit.early_moment(Q(3),Q(2),e,d))

    def test_negative_absolute_budget_refused(self):
        with self.assertRaisesRegex(ValueError,'nonnegative heat budget'):
            study.moment_bound(Q(3),Q(2),Q(-1),3)

    def test_exact_boundary_belongs_to_alias_domain(self):
        target = Q(3,2)**5
        bounds = study.duration_bracket(target,5,10,8)
        self.assertEqual(bounds,[Q(1535,1024),Q(3,2)])
        audit.bracket(bounds,target,5,Q(1,1024),8)

    def test_open_duration_sign_required(self):
        target = Q(3,2)**5
        with self.assertRaisesRegex(ValueError,'strict lower duration'):
            audit.bracket(['3/2','1537/1024'],target,5,Q(1,1024),8)
        with self.assertRaisesRegex(ValueError,'bracket limit'):
            study.duration_bracket(target,5,10,1)

    def test_recorded_parent_and_step_specialization(self):
        p = record.load(record.HERE/'protocol.json')
        stage,cards,old,times = record.sources(p)
        self.assertEqual(len(cards),1328)
        self.assertEqual(stage['counts']['sample_covers'],18592)
        row = study.row(cards[0],old[0],p,times)
        self.assertEqual(tuple(row['directions']),('Cc','h'))
        self.assertTrue(all(b['reference_peak_refutes'] for d in row['directions'].values() for b in d['budgets']))

    def test_closed_pointwise_midpoint(self):
        eps = Q(1,10)
        first,second = Q(1,4),Q(1,4)+2*eps
        shared = (first+second)/2
        self.assertEqual((abs(shared-first),abs(shared-second)),(eps,eps))
