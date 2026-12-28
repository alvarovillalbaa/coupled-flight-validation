"""Frozen, bounded first capture and exact replay of the thermal inverse study."""

import argparse
from collections import Counter
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
import time

import thermal

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def encoded(data):
    return (json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_new(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as handle:
        handle.write(encoded(data))


def check_freeze():
    frozen = json.loads((HERE / 'freeze.json').read_text())
    for path, expected in frozen['files'].items():
        assert sha(ROOT / path) == expected, path


def freeze():
    paths = set(json.loads((ROOT / 'experiments/main-freeze.json').read_text())['files'])
    paths.update(['experiments/main-freeze.json', 'experiments/pilot-freeze.json',
                  'validation/measurement-plan.md', 'docs/references/model.md'])
    paths.update(str(p.relative_to(ROOT)) for p in HERE.rglob('*')
                 if p.is_file() and p.suffix in ('.py', '.json', '.md')
                 and 'results' not in p.parts and p.name != 'freeze.json')
    write_new(HERE / 'freeze.json', {'version': 'ae06/surface-identifiability/1.0.0',
                                    'files': {p: sha(ROOT / p) for p in sorted(paths)}})


def cards():
    protocol = json.loads((HERE / 'protocol.json').read_text())['parameters']
    rows = []
    for hi, h in enumerate(protocol['convection_W_K']):
        for ri, ratio in enumerate(protocol['normalized_conductance_ratios']):
            rows.append((f'h{hi}-r{ri}', thermal.card(1800, thermal.ALPHA * Q(h) * Q(ratio), h)))
    for k in protocol['additional_original_conductances_at_28_over_5']:
        rows.append(('h1-source-k' + k, thermal.card(1800, k, Q(28, 5))))
    assert len(rows) == 19 and len({p for _, p in rows}) == 19
    return rows


def capture():
    check_freeze()
    started = time.monotonic()
    rows, solves = [], 0
    maxima = {'balance_relative': 0., 'first_h_surface_pair_K': 0., 'coarse_fine_sample_K': 0.}
    slope_counts, cooling_counts, box_counts = Counter(), Counter(), Counter()
    for ident, parameters in cards():
        partner = thermal.paired(parameters)
        assert thermal.transfer(parameters) == thermal.transfer(partner)
        assert thermal.paired(partner) == parameters
        other_h = Q(28, 5) if parameters[2] == 5 else Q(5)
        a, b, h = thermal.transfer(parameters)
        b2 = thermal.transfer((parameters[0], parameters[1], other_h))[1]
        assert thermal.recover_two_cooling(b, b2, h, other_h) == parameters[:2]
        ratio = parameters[1] / (thermal.ALPHA * h)
        budgets = [thermal.sensitivity(parameters, other_h, e) for e in map(Q, ('0', '1/10000', '1/1000', '1/100'))]
        for budget in budgets:
            slope_counts[budget['core_slope']] += 1
            cooling_counts[budget['second_cooling_B']] += 1
            box_counts[budget['surface_coefficient_box']] += 1
        row = {'id': ident, 'parameters_C_k_h': list(map(str, parameters)),
               'partner_C_k_h': list(map(str, partner)), 'surface_A_B_h': list(map(str, (a, b, h))),
               'alternate_h': str(other_h), 'distinct_parameters': parameters != partner,
               'capacity_B_relative_condition': None if ratio == 1 else str((ratio + 1) / abs(ratio - 1)),
               'relative_slope_separation_threshold': str(abs(ratio - 1) / (ratio + 1)),
               'sensitivity': budgets, 'probes': []}
        for profile in ('step', 'pulse', 'ramp'):
            probe = {'profile': profile, 'conditions': []}
            for cooling in (h, other_h):
                condition = {'h': str(cooling), 'runs': []}
                previous = None
                for step in (.5, .25, .125):
                    pair = [thermal.trajectory((p[0], p[1], cooling), profile, step) for p in (parameters, partner)]
                    solves += 2
                    for run in pair: maxima['balance_relative'] = max(maxima['balance_relative'], run['balance_relative'])
                    if cooling == h:
                        maxima['first_h_surface_pair_K'] = max(maxima['first_h_surface_pair_K'],
                            max(abs(x[2] - y[2]) for x, y in zip(pair[0]['trace'], pair[1]['trace'], strict=True)))
                    if previous:
                        maxima['coarse_fine_sample_K'] = max(maxima['coarse_fine_sample_K'],
                            max(abs(x[j] - y[j]) for old, new in zip(previous, pair, strict=True)
                                for x, y in zip(old['trace'], new['trace'], strict=True) for j in (1, 2)))
                    condition['runs'].append({'step_s': step, 'members': pair})
                    previous = pair
                probe['conditions'].append(condition)
            row['probes'].append(probe)
        rows.append(row)
        if time.monotonic() - started > 120:
            raise TimeoutError('primary phase 120 s budget')
    assert solves == 684 and len(rows) == 19
    assert maxima['balance_relative'] <= 1e-11
    assert maxima['first_h_surface_pair_K'] <= 1e-9
    assert maxima['coarse_fine_sample_K'] <= 1e-6
    return {'version': 'ae06/surface-identifiability/1.0.0', 'freeze_sha256': sha(HERE / 'freeze.json'),
            'rows': rows, 'summary': {'parameter_cards': 19, 'distinct_parameter_pairs': sum(r['distinct_parameters'] for r in rows),
            'fold_controls': sum(not r['distinct_parameters'] for r in rows), 'trajectory_solves': solves,
            'core_slope_budget_counts': dict(slope_counts), 'second_h_B_budget_counts': dict(cooling_counts),
            'surface_coefficient_box_counts': dict(box_counts), **maxima},
            'heat_is_prescribed_and_identical': True, 'full_coupled_equivalence_claimed': False,
            'physical_validation': False, 'new_measurements': 0, 'new_untouched_holdout': False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=('freeze', 'capture', 'audit', 'replay-study', 'replay-audit'))
    args = parser.parse_args()
    if args.mode == 'freeze':
        freeze(); print(json.dumps({'freeze_sha256': sha(HERE / 'freeze.json')})); return
    target = HERE / 'results' / ('study.json' if args.mode in ('capture', 'replay-study') else 'audit.json')
    try:
        if args.mode in ('capture', 'replay-study'):
            data = capture()
        else:
            check_freeze()
            import audit
            data = audit.audit()
        if args.mode.startswith('replay'):
            assert target.read_bytes() == encoded(data), 'replay bytes differ'
        else:
            write_new(target, data)
    except Exception as error:
        failure = HERE / 'results' / (args.mode + '-first-failure.json')
        if not failure.exists(): write_new(failure, {'phase': args.mode, 'error_type': type(error).__name__, 'error': str(error)})
        raise
    print(json.dumps({'mode': args.mode, 'status': 'PASS', 'sha256': sha(target), 'summary': data.get('summary', data)}, sort_keys=True))


if __name__ == '__main__':
    main()
