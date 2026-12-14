"""Reconstruct derivative bounds, endpoint coverage and budget totals independently."""
import argparse
from fractions import Fraction as Q
from math import comb

import record


def moment(lag_degree, time):
    """Integral of (time-u)^lag_degree * u^2 over [0,time]."""
    return time**(lag_degree + 3) * sum(
        Q((-1)**j * comb(lag_degree, j), j + 3) for j in range(lag_degree + 1)
    )


def check_row(old, common, actual, p):
    theta = {name: Q(value) for name, value in old['parameters'].items()}
    assert set(theta) == set(record.parent.NAMES) and min(theta.values()) > 0
    assert actual['parameter_index'] == old['parameter_index'] == common['parameter_index']
    for label, source in [('observations', 'observations_K'), ('parameters', 'parameters')]:
        assert actual['source_' + label + '_sha256'] == common['source_' + label + '_sha256'] == record.digest(old[source])
    assert actual['inherited_statuses'] == [v['status'] for v in common['fixed']]
    assert set(actual['cases']) == {'Cc', 'h'}
    times = p['times_s']
    rise_coeff = Q(p['heat_W']) / theta['Cm'] * theta['g'] / (2 * theta['Cs'])
    exit_sensor = theta['g'] / theta['Cm']
    for direction, case in actual['cases'].items():
        alternate = theta.copy()
        alternate[direction] = Q(case['replacement'])
        assert {name for name in theta if theta[name] != alternate[name]} == {direction}
        assert alternate[direction] / theta[direction] == Q(p['scale'])
        assert alternate[direction] > (1 + Q(p['relative_diameter'])) * theta[direction]
        if direction == 'Cc':
            perturbation = theta['k']/theta['Cc'] - alternate['k']/alternate['Cc']
            to_sensor = exit_sensor * theta['k'] / (2 * theta['Cs'])
            lag_degree = 2
        else:
            perturbation = alternate['h']/alternate['Cs'] - theta['h']/theta['Cs']
            to_sensor = exit_sensor
            lag_degree = 1
        errors = []
        for t, reading, cap, cover in zip(times, old['observations_K'], case['caps_K'], case['covers_K'], strict=True):
            delta = rise_coeff * perturbation * to_sensor * moment(lag_degree, t)
            assert Q(cap) == delta and delta >= 0
            lo, hi = map(Q, reading)
            center, radius = map(Q, cover)
            assert Q(0) <= lo <= hi and radius >= 0
            endpoints = (lo, hi, max(Q(0), lo - delta))
            assert all(center - radius <= endpoint <= center + radius for endpoint in endpoints)
            assert center - radius == min(endpoints) and center + radius == max(endpoints)
            if t == 0:
                assert lo == hi == delta == center == radius == 0
            errors.append(radius)
        assert Q(case['certified_error_K']) == max(errors)
        assert case['witnesses'] == [all(r <= Q(e) for r in errors) for e in p['error_budgets_K']]


def totals(rows, p):
    result = []
    for i, epsilon in enumerate(p['error_budgets_K']):
        group = dict.fromkeys(('Cc', 'h', 'both', 'single_coordinate_union', 'inherited_common_scale',
                               'additional_over_common_scale', 'all_witnesses_union', 'unrefuted'), 0)
        for row in rows:
            c, h = (row['cases'][key]['witnesses'][i] for key in ('Cc', 'h'))
            inherited = row['inherited_statuses'][i] == 'REFUTED_UNIFORM_PARAMETER_BOX'
            group['Cc'] += c
            group['h'] += h
            group['both'] += c and h
            group['single_coordinate_union'] += c or h
            group['inherited_common_scale'] += inherited
            group['additional_over_common_scale'] += (c or h) and not inherited
            group['all_witnesses_union'] += inherited or c or h
            group['unrefuted'] += not (inherited or c or h)
        result.append({'epsilon_K': epsilon, **group})
    return result


def evaluate(study, rows, cards, common, p, freeze, study_sha):
    assert len(rows) == len(cards) == len(common) == p['source_cards']
    assert study['status'] == 'PASS' and study['version'] == record.VERSION and study['freeze_sha256'] == freeze
    assert study['parent_pins'] == record.PINS and study['limits'] == p['limits']
    assert study['new_measurements'] == 0 and study['physical_validation'] is False and study['operating_authority'] == 'none'
    for card, source, row in zip(cards, common, rows, strict=True):
        check_row(card, source, row, p)
    counts = {'cards': len(rows), 'alternatives': 2*len(rows), 'sample_covers': 14*len(rows), 'budget_decisions': 4*len(rows)}
    budgets = totals(rows, p)
    assert study['counts'] == counts and study['budgets'] == budgets
    assert [v['inherited_common_scale'] for v in budgets] == [848, 1328]
    return {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': freeze, 'study_sha256': study_sha,
            'counts': counts, 'budgets': budgets, 'individual_caps_rebuilt': counts['sample_covers'],
            'endpoint_inclusions_checked': 3 * counts['sample_covers'], 'unchanged_coordinates_checked': 5 * counts['alternatives'],
            'physical_validation': False}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    path = record.HERE / 'results/study.json'
    assert record.sha(path) == a.study_sha256
    study = record.load(path)
    cards, common = record.source(p)
    value = evaluate(study, record.read_tape(study['tape'])['rows'], cards, common, p, a.freeze_sha256, a.study_sha256)
    out = record.HERE / 'results/audit.json'
    if a.mode == 'capture':
        record.write(out, value)
    else:
        assert record.sha(out) == a.audit_sha256 and out.read_bytes() == record.encoded(value)
    print(record.encoded(value).decode(), end='')


if __name__ == '__main__':
    main()
