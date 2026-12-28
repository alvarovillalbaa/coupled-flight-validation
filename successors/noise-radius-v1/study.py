"""Complete source cohort, fixed comparisons and positive uniform noise radii."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import time
import inverse
import record


def short_result(result, width):
    return {'status': result['status'], 'reason': result.get('reason'),
            'relative_diameter': None if width is None else str(width), 'full_result_sha256': record.digest(result)}


def radius(y, p):
    ceiling = Q(p['radius_ceiling_K'])
    q, spacing = Q(p['step_W']), Q(p['spacing_s'])
    trials = []
    cache = {}

    def attempt(n):
        if n not in cache:
            assert len(trials) < p['maximum_radius_trials_per_card']
            good, result, width = inverse.trial(y, q, spacing, ceiling/2**n, p)
            cache[n] = (good, result, width)
            trials.append({'halving_exponent': n, 'accepted': good, **short_result(result, width)})
        return cache[n]

    maximum = p['maximum_halving_exponent']
    n, bad, good = 0, None, None
    while n <= maximum:
        if attempt(n)[0]:
            good = n
            break
        bad = n
        n = 1 if n == 0 else n*2
    if good is None:
        return {'status': 'UNRESOLVED_RADIUS_CAP', 'trials': trials, 'accepted': None, 'adjacent_larger': None}
    if bad is not None:
        while good-bad > 1:
            midpoint = (good+bad)//2
            if attempt(midpoint)[0]:
                good = midpoint
            else:
                bad = midpoint
    accepted = cache[good]
    return {'status': 'CERTIFIED_POSITIVE_UNIFORM_RADIUS', 'trials': trials,
            'halving_exponent': good, 'epsilon_K': str(ceiling/2**good), 'data_box_halfwidth_K': str(2*ceiling/2**good),
            'accepted': accepted[1], 'relative_diameter': str(accepted[2]),
            'adjacent_larger': None if good == 0 else next(v for v in trials if v['halving_exponent'] == good-1)}


def run(pin, mode):
    p = record.checked(pin)
    began = time.monotonic()
    rows = []
    fixed_counts, radius_counts = Counter(), Counter()
    source = record.source()
    for i, old in enumerate(source):
        y = [tuple(map(Q, v)) for v in old['observations_K']]
        fixed = []
        for error in map(Q, p['fixed_comparison_budgets_K']):
            result = inverse.finite(y, Q(p['step_W']), Q(p['spacing_s']), error, p)
            fixed_counts[str(error), result['status'], result.get('reason', '')] += 1
            fixed.append(result)
        robust = radius(y, p)
        radius_counts[robust['status']] += 1
        for result in fixed+[robust['accepted']]:
            if result is not None and result['status'] == 'CERTIFIED_CONDITIONAL_ENCLOSURE':
                assert all(Q(a) <= Q(old['parameters'][name]) <= Q(b) for name, (a, b) in result['parameters'].items()), i
        rows.append({'parameter_index': i, 'source_observations_sha256': record.digest(old['observations_K']),
                     'fixed': fixed, 'radius': robust})
        if (i+1) % 25 == 0:
            print(json.dumps({'complete_noise_cards': i+1}), flush=True)
        if time.monotonic()-began > p['phase_wall_seconds']:
            raise TimeoutError('registered full noise-radius phase budget')
    assert len(rows) == 1328
    binding = record.tape({'rows': rows}, mode)
    return {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': pin,
            'source_study_sha256': record.sha(record.PARENT/'results/study.json'), 'counts': {'source_cards': 1328, 'fixed_positive_error_roles': 2656,
            'radius_roles': 1328, 'radius_status_counts': dict(radius_counts), 'radius_trials': sum(len(row['radius']['trials']) for row in rows)},
            'fixed_summary': [{'error_halfwidth_K': error, 'status': status, 'reason': reason, 'count': count}
                              for (error, status, reason), count in sorted(fixed_counts.items())],
            'tape': binding, 'relative_diameter_target': p['relative_diameter'],
            'uniform_doubled_error_box': True, 'maximal_noise_tolerance_claimed': False, 'statistical_coverage_claimed': False,
            'noisy_point_uniqueness_claimed': False, 'new_measurements': 0, 'physical_validation': False,
            'native_admission': False, 'operating_authority': 'none', 'limits': p['limits']}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    value = run(args.freeze_sha256, args.mode)
    target = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(target, value)
    else:
        assert record.sha(target) == args.study_sha256 and target.read_bytes() == record.encoded(value)
    print(json.dumps({'status': 'PASS', 'counts': value['counts'], 'study_sha256': record.sha(target)}))
