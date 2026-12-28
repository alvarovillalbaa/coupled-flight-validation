"""Generate exact one-coordinate witness certificates for the sealed cohort."""
import argparse
from fractions import Fraction as Q
import json

import record


def cap(theta, direction, heat, scale, seconds):
    cc, cs, cm, k, g, h = (theta[name] for name in record.parent.NAMES)
    if direction == 'Cc':
        return (1 - 1/scale) * heat * g**2 * k**2 * seconds**5 / (120 * cc * cs**2 * cm**2)
    assert direction == 'h'
    return (scale - 1) * heat * g**2 * h * seconds**4 / (24 * cs**2 * cm**2)


def midpoint(lo, hi, difference):
    assert 0 <= lo <= hi and difference >= 0
    floor = max(Q(0), lo - difference)
    return (hi + floor)/2, (hi - floor)/2


def row(card, common, p):
    theta = {name: Q(card['parameters'][name]) for name in record.parent.NAMES}
    readings = [tuple(map(Q, item)) for item in card['observations_K']]
    heat, scale = Q(p['heat_W']), Q(p['scale'])
    assert all(v > 0 for v in theta.values()) and set(theta) == set(card['parameters'])
    assert readings[0] == (0, 0) and scale - 1 > Q(p['relative_diameter'])
    cases = {}
    for direction in p['directions']:
        bounds = [cap(theta, direction, heat, scale, t) for t in p['times_s']]
        covers = [midpoint(*box, d) for box, d in zip(readings, bounds, strict=True)]
        radius = max(r for _, r in covers)
        cases[direction] = {'replacement': scale * theta[direction], 'caps_K': bounds, 'covers_K': covers,
                            'certified_error_K': radius,
                            'witnesses': [radius <= Q(e) for e in p['error_budgets_K']]}
    return {'parameter_index': card['parameter_index'], 'source_observations_sha256': record.digest(card['observations_K']),
            'source_parameters_sha256': record.digest(card['parameters']),
            'inherited_statuses': [item['status'] for item in common['fixed']], 'cases': cases}


def summarize(rows, p):
    groups = []
    for i, budget in enumerate(p['error_budgets_K']):
        cc = {r['parameter_index'] for r in rows if r['cases']['Cc']['witnesses'][i]}
        h = {r['parameter_index'] for r in rows if r['cases']['h']['witnesses'][i]}
        common = {r['parameter_index'] for r in rows if r['inherited_statuses'][i] == 'REFUTED_UNIFORM_PARAMETER_BOX'}
        groups.append({'epsilon_K': budget, 'Cc': len(cc), 'h': len(h), 'both': len(cc & h),
                       'single_coordinate_union': len(cc | h), 'inherited_common_scale': len(common),
                       'additional_over_common_scale': len((cc | h) - common),
                       'all_witnesses_union': len(cc | h | common), 'unrefuted': len(rows) - len(cc | h | common)})
    return groups


def report(rows, p, pin, binding):
    return {'version': record.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'parent_pins': record.PINS,
            'tape': binding, 'counts': {'cards': len(rows), 'alternatives': 2*len(rows),
                                       'sample_covers': 14*len(rows), 'budget_decisions': 4*len(rows)},
            'budgets': summarize(rows, p), 'new_measurements': 0, 'physical_validation': False,
            'operating_authority': 'none', 'limits': p['limits']}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    a = cli.parse_args()
    p = record.checked(a.freeze_sha256)
    cards, common = record.source(p)
    rows = [row(c, g, p) for c, g in zip(cards, common, strict=True)]
    path = record.HERE / 'results/study.json'
    result = report(rows, p, a.freeze_sha256, record.tape(rows, a.mode))
    if a.mode == 'capture':
        record.write(path, result)
    else:
        assert record.sha(path) == a.study_sha256 and path.read_bytes() == record.encoded(result)
    print(json.dumps({'status': 'PASS', 'counts': result['counts'], 'budgets': result['budgets'],
                      'study_sha256': record.sha(path)}))


if __name__ == '__main__':
    main()
