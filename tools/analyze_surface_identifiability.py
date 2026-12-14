"""Descriptive readback of the pinned thermal identifiability study."""

import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'successors/surface-identifiability-v1'
OUT = ROOT / 'docs/results/2026/11-18'
PINS = {'freeze.json': '46f36a59cdad584e6cd436b7156a69250a446cdaec82ec3fdecbee2d8b8eb43d',
        'results/study.json': '8ddec2ac4c470008b8c573ae6c42c7b6403ee06186bb52e49f682e58d886ccf8',
        'results/audit.json': '6098761acece1ef6b21ccf9b8dc4f7872c5ebbb814fa0d6f93ba8c3ebae9ee58'}


def analyze():
    for relative, digest in PINS.items():
        assert hashlib.sha256((BASE / relative).read_bytes()).hexdigest() == digest, relative
    frozen = json.loads((BASE / 'freeze.json').read_text())
    for relative, digest in frozen['files'].items():
        assert hashlib.sha256((ROOT / relative).read_bytes()).hexdigest() == digest, relative
    study = json.loads((BASE / 'results/study.json').read_text())
    audit = json.loads((BASE / 'results/audit.json').read_text())
    assert audit['status'] == 'PASS' and audit['study_sha256'] == PINS['results/study.json']
    scope = json.loads((OUT / 'surface-identifiability-counter-scope.json').read_text())
    assert scope['reported_value'] == audit['exact_rational_grouped_checks']
    rows, example = [], None
    maximum_core_difference = maximum_second_h_surface_difference = 0.
    point_count = 0
    for card in study['rows']:
        c, k, h = map(Q, card['parameters_C_k_h'])
        pc, pk, _ = map(Q, card['partner_C_k_h'])
        first_core_gap = second_surface_gap = 0.
        probe_examples = []
        for probe in card['probes']:
            conditions = []
            for ci, condition in enumerate(probe['conditions']):
                members = condition['runs'][-1]['members']
                assert condition['runs'][-1]['step_s'] == .125
                point_count += sum(len(member['trace']) for member in members)
                core_gap = max(abs(x[1] - y[1]) for x, y in zip(members[0]['trace'], members[1]['trace'], strict=True))
                surface_gap = max(abs(x[2] - y[2]) for x, y in zip(members[0]['trace'], members[1]['trace'], strict=True))
                if ci == 0: first_core_gap = max(first_core_gap, core_gap)
                else: second_surface_gap = max(second_surface_gap, surface_gap)
                conditions.append({'h_W_K': float(Q(condition['h'])),
                                   'final_core_rise_K': [member['trace'][-1][1] for member in members],
                                   'final_surface_rise_K': [member['trace'][-1][2] for member in members],
                                   'max_sampled_core_pair_difference_K': core_gap,
                                   'max_sampled_surface_pair_difference_K': surface_gap})
            probe_examples.append({'profile': probe['profile'], 'conditions': conditions})
        maximum_core_difference = max(maximum_core_difference, first_core_gap)
        maximum_second_h_surface_difference = max(maximum_second_h_surface_difference, second_surface_gap)
        row = {'card_id': card['id'], 'h_W_K': float(h), 'C_J_K': float(c), 'k_W_K': float(k),
               'partner_C_J_K': float(pc), 'partner_k_W_K': float(pk),
               'distinct': card['distinct_parameters'],
               'capacity_B_relative_condition': None if card['capacity_B_relative_condition'] is None else float(Q(card['capacity_B_relative_condition'])),
               'core_slope_relative_error_strict_threshold': float(Q(card['relative_slope_separation_threshold'])),
               'max_sampled_first_h_core_pair_difference_K': first_core_gap,
               'max_sampled_second_h_surface_pair_difference_K': second_surface_gap}
        rows.append(row)
        if (c, k, h) == (1800, 12, 5):
            example = {'card': row, 'surface_A_B_h_exact': card['surface_A_B_h'],
                       'core_initial_slope_K_s_for_100W': [float(Q(100) / (Q(3, 5) * capacity)) for capacity in (c, pc)],
                       'one_percent_B_capacity_interval_J_K': next(b['two_h_capacity_interval_J_K'] for b in card['sensitivity'] if b['epsilon'] == '1/100'),
                       'probes': probe_examples}
    assert example is not None and len(rows) == 19 and point_count == 2964
    stream = io.StringIO(newline=''); writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader(); writer.writerows(rows)
    summary = {'status': 'PASS', 'version': study['version'], 'pins': PINS,
               **study['summary'], 'fine_sample_points_read_back': point_count,
               'max_sampled_first_h_core_pair_difference_K': maximum_core_difference,
               'max_sampled_second_h_surface_pair_difference_K': maximum_second_h_surface_difference,
               'maximum_finite_capacity_B_relative_condition': max(r['capacity_B_relative_condition'] for r in rows if r['capacity_B_relative_condition'] is not None),
               'Decimal80_sample_comparisons': audit['Decimal80_sample_comparisons'],
               'audited_invariant_groups': scope['reported_value'], 'counter_scope': scope['current_interpretation'],
               'native_thermal_RHS_comparisons': audit['native_thermal_RHS_comparisons'],
               'maximum_fine_sample_absolute_K': audit['maximum_fine_sample_absolute_K'],
               'maximum_native_RHS_absolute_K_s': audit['maximum_native_RHS_absolute_K_s'],
               'native_card_example': example, 'per_card': rows,
               'physical_validation': False, 'new_measurements': 0, 'new_untouched_holdout': False,
               'full_coupled_equivalence_claimed': False,
               'interpretation': 'Known prescribed heat, constant known convection, fixed split and zero initial rises; no full feedback equivalence or physical parameter fit.'}
    return summary, stream.getvalue().encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    result, table = analyze(); raw = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + '\n').encode()
    for path, data in [(OUT / 'surface-identifiability-analysis.json', raw), (OUT / 'surface-identifiability-cards.csv', table)]:
        if args.check: assert path.read_bytes() == data, str(path)
        else:
            with path.open('xb') as handle: handle.write(data)
    print(json.dumps({k: result[k] for k in ('status', 'parameter_cards', 'distinct_parameter_pairs', 'fold_controls',
                                           'trajectory_solves', 'Decimal80_sample_comparisons')}, sort_keys=True))
