"""Exposed T2 transfer, ambiguity and information controls; no matrix capture."""
import copy
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import model
import audit
import record


def fixture(equal=False):
    return {'Cc': Q(2), 'Cs': Q(3), 'Cm': Q(1), 'k': Q(1), 'g': Q(1, 2) if equal else Q(1, 3)}


def recover(p): return model.inverse(model.forward(p, Q(1)), model.forward(p, Q(2)), Q(1), Q(2))


class Loading(unittest.TestCase):
    def test_forward_worked(self):
        self.assertEqual(model.forward(fixture(), Q(1)), list(map(Q, [1, 11, 29, 18])))

    def test_independent_determinant(self):
        for h in map(Q, [1, 2, 7]): self.assertEqual(model.forward(fixture(), h), audit.determinant(fixture(), h))
        self.assertEqual(model.signature(fixture()), audit.signature(fixture()))

    def test_mirror_all_h(self):
        p = fixture(); mirror = {'Cc': p['Cm'], 'Cs': p['Cs'], 'Cm': p['Cc'], 'k': p['g'], 'g': p['k']}
        self.assertNotEqual(p, mirror); self.assertEqual(model.signature(p), model.signature(mirror))

    def test_two_positive_candidates(self):
        p = fixture(); inv = recover(p)
        self.assertEqual(inv['status'], 'TWO_CANDIDATES'); self.assertEqual(len(inv['candidates']), 2); self.assertIn(p, inv['candidates'])
        self.assertEqual(inv, audit.inverse(model.forward(p, Q(1)), model.forward(p, Q(2)), Q(1), Q(2)))

    def test_known_branch_selects(self):
        p = fixture(); r = model.constrained(recover(p), {'branch_time': p['Cm']/p['g']})
        self.assertEqual(r['status'], 'UNIQUE_GIVEN_SENSOR_FACTS'); self.assertEqual(r['candidates'], [p])

    def test_known_capacity_generic(self):
        p = fixture(); self.assertEqual(model.constrained(recover(p), {'sensor_capacity': p['Cm']})['candidates'], [p])

    def test_equal_capacities_still_two(self):
        p = dict(fixture(), Cm=Q(2), g=Q(2, 3))
        self.assertEqual(model.constrained(recover(p), {'sensor_capacity': Q(2)})['status'], 'TWO_CANDIDATES')

    def test_full_sensor_facts(self):
        for p in [fixture(), fixture(True), dict(fixture(), Cm=Q(2), g=Q(2, 3))]:
            r = model.constrained(recover(p), {'sensor_capacity': p['Cm'], 'sensor_coupling': p['g']})
            self.assertEqual(r['candidates'], [p]); self.assertEqual(r['status'], 'UNIQUE_GIVEN_SENSOR_FACTS')

    def test_repeated_branch_continuum(self):
        inv = recover(fixture(True)); self.assertEqual(inv['status'], 'CONTINUUM')
        self.assertEqual(inv['continuum']['core_capacity_open_interval'], [Q(0), Q(3)])
        for c in [Q(1, 10), Q(1), Q(29, 10)]:
            self.assertEqual(model.signature(model.member(inv['continuum'], c)), model.signature(fixture(True)))

    def test_known_branch_does_not_split_continuum(self):
        r = model.constrained(recover(fixture(True)), {'branch_time': Q(2)})
        self.assertEqual(r['status'], 'CONTINUUM')

    def test_capacity_fixes_continuum(self):
        p = fixture(True); self.assertEqual(model.constrained(recover(p), {'sensor_capacity': p['Cm']})['candidates'], [p])

    def test_continuum_core_DC(self):
        dc = model.core_dc(recover(fixture(True)), Q(1))
        self.assertEqual(dc, {'status': 'OPEN_UNBOUNDED_RANGE', 'lower_open_K_W': Q(5, 3), 'upper': 'unbounded'})

    def test_finite_core_DC_differs(self):
        dc = model.core_dc(recover(fixture()), Q(1))
        self.assertEqual(sorted(dc['values_K_W']), [Q(2), Q(4)]); self.assertTrue(dc['different_core_DC'])

    def test_repeated_cooling_is_insufficient(self):
        P = model.forward(fixture(), Q(1)); r = model.inverse(P, P, Q(1), Q(1))
        self.assertEqual(r['status'], 'INSUFFICIENT_DISTINCT_COOLING'); self.assertIsNone(r['invariants'])

    def test_inconsistent_repeated_cooling(self):
        P = model.forward(fixture(), Q(1)); changed = list(P); changed[1] += 1
        self.assertEqual(model.inverse(P, changed, Q(1), Q(1))['status'], 'INCOMPATIBLE_REPEATED_COOLING')

    def test_shared_cubic_refusal(self):
        p = fixture(); a = model.forward(p, Q(1)); b = model.forward(p, Q(2)); b[3] += 1
        self.assertEqual(model.inverse(a, b, Q(1), Q(2))['status'], 'INCOMPATIBLE_SHARED_CUBIC')

    def test_physical_normalization(self):
        p = fixture(); a = model.forward(p, Q(1)); b = model.forward(p, Q(2)); a[0] = Q(7)
        self.assertEqual(model.inverse(a, b, Q(1), Q(2))['status'], 'INCOMPATIBLE_NORMALIZATION')

    def test_nonrational_root_is_unresolved_not_no_model(self):
        a, b = list(map(Q, [1, 6, 7, 1])), list(map(Q, [2, 9, 8, 1]))
        self.assertEqual(model.inverse(a, b, Q(1), Q(2))['status'], 'UNRESOLVED_NONRATIONAL_ROOTS')

    def test_positive_domain(self):
        for key in model.NAMES:
            with self.assertRaises(ValueError): model.signature(dict(fixture(), **{key: Q(0)}))

    def test_root_methods(self):
        for q in [Q(0), Q(9, 16), Q(49, 121)]: self.assertEqual(model.sqrt_exact(q), audit.root(q))
        self.assertIsNone(model.sqrt_exact(Q(2))); self.assertIsNone(audit.root(Q(2)))

    def test_energy_conservation(self):
        p = fixture(); Tc, Ts, Tm, q, h = map(Q, [7, 3, 2, 5, 2])
        dcore = q-p['k']*(Tc-Ts); dsurface = p['k']*(Tc-Ts)-h*Ts-p['g']*(Ts-Tm); dsensor = p['g']*(Ts-Tm)
        self.assertEqual(dcore+dsurface+dsensor, q-h*Ts)

    def test_near_branch_amplification(self):
        x, y = Q(2), Q(202, 100); self.assertEqual((x+y)/abs(x-y), 201)

    def test_no_input_mutation(self):
        p = fixture(); before = copy.deepcopy(p); r = recover(p); model.constrained(r, {'sensor_capacity': p['Cm']}); self.assertEqual(p, before)

    def test_exact_record(self):
        import json
        p = fixture(); self.assertEqual(record.unpack(json.loads(record.encoded(p))), p)


if __name__ == '__main__': unittest.main()
