"""Separate exact state-space and common-center audit; no primary kernel import."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import record


def response_pair(original, value, epsilon, target):
    assert value['status'] == 'REFUTED_UNIFORM_PARAMETER_BOX' and Q(value['epsilon_K']) == epsilon
    s = Q(value['scale'])
    assert s > 1+target and Q(value['minimum_relative_diameter']) == s-1
    theta = {k: Q(v) for k, v in original['parameters'].items()}
    alt = {k: Q(v) for k, v in value['alternative_parameters'].items()}
    assert set(theta) == set(alt) == set(record.NAMES) and all(0 < theta[k] and alt[k] == s*theta[k] for k in theta)
    # Construct C and L separately. C2=s*C and L2=s*L give the same A;
    # the unchanged calibrated heat gives b2=b/s. Zero initial rises then give T2=T/s.
    def mass_stiffness(t):
        capacities = [t[k] for k in ['Cc', 'Cs', 'Cm']]
        k, g, h = (t[n] for n in ['k', 'g', 'h'])
        L = [[k, -k, Q(0)], [-k, k+g+h, -g], [Q(0), -g, g]]
        return capacities, L
    C, L = mass_stiffness(theta)
    C2, L2 = mass_stiffness(alt)
    assert all(C2[i] == s*C[i] for i in range(3))
    assert all(L2[i][j] == s*L[i][j] and L[i][j]/C[i] == L2[i][j]/C2[i] for i in range(3) for j in range(3))
    y = original['observations_K']
    assert len(value['centers_K']) == len(value['cover_radii_K']) == len(y) == 7
    radii = []
    for interval, c, r in zip(y, value['centers_K'], value['cover_radii_K'], strict=True):
        lo, hi, c, r = Q(interval[0]), Q(interval[1]), Q(c), Q(r)
        assert 0 <= lo <= hi and r >= 0
        # Four endpoint residuals verify a literal center, not mere interval overlap.
        distances = [abs(c-v) for v in [lo, hi, lo/s, hi/s]]
        assert max(distances) == r <= epsilon
        assert c == (hi+lo/s)/2
        radii.append(r)
    assert max(radii) == Q(value['maximum_residual_bound_K'])
    return 7


def one(original, noise, row, p):
    target = Q(p['relative_diameter'])
    assert row['parameter_index'] == original['parameter_index']
    assert row['source_observations_sha256'] == record.digest(original['observations_K'])
    assert row['source_parameters_sha256'] == record.digest(original['parameters'])
    assert row['old_positive_error_refusals_preserved'] is True
    theta = original['parameters']
    assert set(theta) == set(record.NAMES) and all(Q(x) > 0 for x in theta.values())
    y = [tuple(map(Q, v)) for v in original['observations_K']]
    assert len(y) == 7 and y[0] == (0, 0) and all(0 <= a <= b for a, b in y)
    lower, upper = map(Q, row['necessary_barrier_interval_K'])
    assert lower == max(a for a, b in y)*target/(2+2*target)
    assert upper == max(b for a, b in y)*target/(2+2*target)
    assert 0 < Q(row['old_sufficient_radius_K']) == Q(noise['radius']['epsilon_K']) < lower <= upper
    assert len(row['fixed']) == 2
    readings = 0
    for declared, value in zip(p['fixed_comparison_budgets_K'], row['fixed'], strict=True):
        eps = Q(declared)
        assert value['status'] in ['NOT_REFUTED_BY_COMMON_SCALE', 'REFUTED_UNIFORM_PARAMETER_BOX']
        assert Q(value['epsilon_K']) == eps
        caps = [a/(b-2*eps) for a, b in y if b > 2*eps]
        cap = min(caps) if caps else None
        assert (None if value['interval_scale_cap'] is None else Q(value['interval_scale_cap'])) == cap
        if value['status'] == 'NOT_REFUTED_BY_COMMON_SCALE':
            assert set(value) == {'status', 'epsilon_K', 'interval_scale_cap'} and cap is not None and cap <= 1+target
        else:
            assert cap is None or Q(value['scale']) <= cap
            readings += response_pair(original, value, eps, target)
    probe = row['probe']
    assert Q(probe['scale']) == Q(p['probe_scale']) and Q(probe['epsilon_K']) > upper
    readings += response_pair(original, probe, Q(probe['epsilon_K']), target)
    return readings


def evaluate(study, tape, cards, noise, p, pin):
    assert study['status'] == 'PASS' and study['version'] == record.VERSION and study['freeze_sha256'] == pin
    assert study['parent_pins'] == record.PINS and study['relative_diameter_target'] == p['relative_diameter']
    assert study['limits'] == p['limits'] and study['new_measurements'] == 0 and study['operating_authority'] == 'none'
    assert all(study[k] is True for k in ['one_direction_necessary_bound_only', 'old_sufficient_radii_retained'])
    assert all(study[k] is False for k in ['point_estimation_impossibility_claimed', 'maximum_true_noise_tolerance_identified', 'new_forward_synthesis', 'physical_validation', 'native_admission'])
    rows = tape['rows']
    assert len(rows) == len(cards) == len(noise) == 1328
    checks = sum(one(c, n, r, p) for c, n, r in zip(cards, noise, rows, strict=True))
    counts = {'source_cards': len(cards), 'fixed_roles': 2656, 'probe_witnesses': 1328,
              'fixed_statuses': dict(Counter(v['status'] for r in rows for v in r['fixed']))}
    assert study['counts'] == counts
    return {'counts': counts, 'common_center_readings_checked': checks, 'parameter_alternatives_checked': checks//7*6,
            'necessary_barrier_intervals_checked': 1328, 'old_sufficient_radii_checked': 1328}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    assert record.sha(record.HERE/'results/study.json') == args.study_sha256
    study = record.load(record.HERE/'results/study.json')
    cards, noise = record.source()
    proof = evaluate(study, record.read_tape(study['tape']), cards, noise, p, args.freeze_sha256)
    value = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': args.freeze_sha256, 'study_sha256': args.study_sha256,
             **proof, 'primary_kernel_imported': False, 'new_forward_synthesis': False,
             'shared_primitives': 'Python Fraction, source admission, canonical JSON and written scaling algebra',
             'prior_signed_forward_reading_containments_reopened': 9296, 'physical_validation': False}
    path = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(path, value)
    else:
        assert record.sha(path) == args.audit_sha256 and path.read_bytes() == record.encoded(value)
    print(json.dumps({'status': 'PASS', **proof, 'audit_sha256': record.sha(path)}))
