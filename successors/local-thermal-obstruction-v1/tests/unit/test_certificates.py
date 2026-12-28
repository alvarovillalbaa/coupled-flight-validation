from copy import deepcopy
from fractions import Fraction as Q
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import audit
import record
import study


class CertificateTests(unittest.TestCase):
    def setUp(self):
        self.protocol = record.load(record.HERE / 'protocol.json')
        self.theta = dict.fromkeys(record.parent.NAMES, Q(1))
        self.source = {'parameter_index': 0, 'parameters': self.theta,
                       'observations_K': [['0', '0']] + [['1/4', '1/3']] * 6}
        self.past = {'parameter_index': 0, 'source_parameters_sha256': record.digest(self.theta),
                     'source_observations_sha256': record.digest(self.source['observations_K']),
                     'fixed': [{'status': 'NOT_REFUTED_BY_COMMON_SCALE'},
                               {'status': 'REFUTED_UNIFORM_PARAMETER_BOX'}]}

    def certificate(self):
        return record.pack(study.row(self.source, self.past, self.protocol))

    def test_core_formula(self):
        self.assertEqual(study.cap(self.theta, 'Cc', Q(1), Q(2), 1), Q(1, 240))
        self.assertEqual(study.cap(self.theta, 'Cc', Q(1), Q(2), 2), 32 * Q(1, 240))

    def test_bath_formula(self):
        self.assertEqual(study.cap(self.theta, 'h', Q(1), Q(2), 1), Q(1, 24))
        self.assertEqual(study.cap(self.theta, 'h', Q(1), Q(2), 2), 16 * Q(1, 24))

    def test_independent_moments(self):
        self.assertEqual(audit.moment(1, 1), Q(1, 12))
        self.assertEqual(audit.moment(2, 1), Q(1, 30))
        self.assertEqual(audit.moment(2, 0), Q(0))

    def test_centers(self):
        self.assertEqual(study.midpoint(Q(2), Q(4), Q(1)), (Q(5, 2), Q(3, 2)))
        self.assertEqual(study.midpoint(Q(2), Q(4), Q(3)), (Q(2), Q(2)))
        self.assertEqual(study.midpoint(Q(0), Q(0), Q(0)), (Q(0), Q(0)))

    def test_exact_budget_equality_admitted(self):
        p = dict(self.protocol)
        p['error_budgets_K'] = [self.certificate()['cases']['Cc']['certified_error_K']]
        value = record.pack(study.row(self.source, self.past, p))
        self.assertEqual(value['cases']['Cc']['witnesses'], [True])
        audit.check_row(self.source, self.past, value, p)

    def test_forged_certificates_refused(self):
        valid = self.certificate()
        audit.check_row(self.source, self.past, valid, self.protocol)
        for label, corrupt in [
            ('replacement', lambda x: x['cases']['Cc'].update(replacement='101/100')),
            ('radius', lambda x: x['cases']['h']['covers_K'][-1].__setitem__(1, '0')),
            ('center', lambda x: x['cases']['h']['covers_K'][-1].__setitem__(0, '0')),
            ('short-tape', lambda x: x['cases']['h']['caps_K'].pop()),
            ('optimistic-cap', lambda x: x['cases']['h']['caps_K'].__setitem__(-1, '0')),
            ('optimistic-classification', lambda x: x['cases']['h']['witnesses'].__setitem__(0, True)),
            ('wrong-source', lambda x: x.update(source_observations_sha256='0' * 64)),
            ('wrong-parent-status', lambda x: x['inherited_statuses'].reverse()),
        ]:
            with self.subTest(label=label):
                forged = deepcopy(valid)
                corrupt(forged)
                with self.assertRaises((AssertionError, ValueError)):
                    audit.check_row(self.source, self.past, forged, self.protocol)

    def test_independent_totals(self):
        rows = [self.certificate()]
        self.assertEqual(audit.totals(rows, self.protocol), study.summarize(rows, self.protocol))
        self.assertEqual(audit.totals(rows, self.protocol)[0]['unrefuted'], 1)
        self.assertEqual(audit.totals(rows, self.protocol)[1]['all_witnesses_union'], 1)
