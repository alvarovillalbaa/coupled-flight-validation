"""Bounded parallel replay of the unchanged frozen per-card computations.

The serial first capture remains authoritative. Every source card, numerical
function, trial and full canonical output must match it. This changes only
replay scheduling; it cannot capture or replace scientific results.
"""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
import json
import multiprocessing
from pathlib import Path
import sys
import time

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/noise-radius-v1'
sys.path.insert(0, str(STAGE))
import record
import inverse
import study


def card(task):
    index, old, p = task
    observations = [tuple(map(Q, pair)) for pair in old['observations_K']]
    fixed = [inverse.finite(observations, Q(p['step_W']), Q(p['spacing_s']), Q(error), p)
             for error in p['fixed_comparison_budgets_K']]
    radius = study.radius(observations, p)
    for result in fixed+[radius['accepted']]:
        if result is not None and result['status'] == 'CERTIFIED_CONDITIONAL_ENCLOSURE':
            assert all(Q(a) <= Q(old['parameters'][name]) <= Q(b) for name, (a, b) in result['parameters'].items())
    return record.pack({'parameter_index': index, 'source_observations_sha256': record.digest(old['observations_K']),
                        'fixed': fixed, 'radius': radius})


def replay(pin, expected, workers):
    assert workers in [1, 2, 3]
    p = record.checked(pin)
    assert record.sha(STAGE/'results/study.json') == expected
    source = record.source()
    tasks = ((index, old, p) for index, old in enumerate(source))
    rows = []
    began = time.monotonic()
    pool = ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context('spawn'))
    try:
        for value in pool.map(card, tasks, chunksize=1):
            rows.append(value)
            if len(rows) % 50 == 0:
                print(json.dumps({'replayed_frozen_noise_cards': len(rows), 'workers': workers}), flush=True)
            if time.monotonic()-began > p['phase_wall_seconds']:
                raise TimeoutError('registered replay phase budget')
    except BaseException:
        pool.shutdown(wait=True, cancel_futures=True)
        raise
    else:
        pool.shutdown(wait=True)
    assert len(rows) == 1328
    binding = record.tape({'rows': rows}, 'replay')
    fixed_counts, radius_counts = Counter(), Counter()
    for row in rows:
        radius_counts[row['radius']['status']] += 1
        for error, result in zip(map(Q, p['fixed_comparison_budgets_K']), row['fixed'], strict=True):
            fixed_counts[str(error), result['status'], result.get('reason', '')] += 1
    value = {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': pin,
             'source_study_sha256': record.sha(record.PARENT/'results/study.json'), 'counts': {'source_cards': 1328, 'fixed_positive_error_roles': 2656,
             'radius_roles': 1328, 'radius_status_counts': dict(radius_counts), 'radius_trials': sum(len(row['radius']['trials']) for row in rows)},
             'fixed_summary': [{'error_halfwidth_K': error, 'status': status, 'reason': reason, 'count': count}
                               for (error, status, reason), count in sorted(fixed_counts.items())],
             'tape': binding, 'relative_diameter_target': p['relative_diameter'],
             'uniform_doubled_error_box': True, 'maximal_noise_tolerance_claimed': False, 'statistical_coverage_claimed': False,
             'noisy_point_uniqueness_claimed': False, 'new_measurements': 0, 'physical_validation': False,
             'native_admission': False, 'operating_authority': 'none', 'limits': p['limits']}
    record.checked(pin)
    assert (STAGE/'results/study.json').read_bytes() == record.encoded(value)
    print(json.dumps({'status': 'PASS', 'study_sha256': expected, 'workers': workers,
                      'all_frozen_card_functions_and_search_trials_reexecuted': True,
                      'canonical_tape_and_report_identical': True, 'scientific_results_written': False}))


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--workers', type=int, choices=[1, 2, 3], default=2)
    args = cli.parse_args()
    replay(args.freeze_sha256, args.study_sha256, args.workers)
