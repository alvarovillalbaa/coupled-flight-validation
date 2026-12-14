"""All source cards, fixed-budget comparisons and uniform parameter boxes."""
import argparse
from collections import Counter
import csv
from decimal import Decimal as D, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/noise-radius-v1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
import record
import audit


def pins():
    result = record.load(OUT/'noise-radius-pins.json')
    assert set(result) == {'freeze.json', 'results/study.json', 'results/audit.json'}
    assert result['freeze.json'] == '1e7964b25180d7e40c5f45162e3eeb2798d0568557a2749429444694e884459a'
    for name, digest in result.items():
        assert record.sha(STAGE/name) == digest
    record.checked(result['freeze.json'])
    return result


def display(value):
    bounds = []
    for rounding in [ROUND_FLOOR, ROUND_CEILING]:
        with localcontext() as context:
            context.prec, context.rounding = 7, rounding
            bounds.append(format(D(value.numerator)/D(value.denominator), '.6e'))
    return bounds


def csv_bytes(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    scientific = pins()
    d, proof = record.load(STAGE/'results/study.json'), record.load(STAGE/'results/audit.json')
    assert d['status'] == proof['status'] == 'PASS' and proof['study_sha256'] == scientific['results/study.json']
    assert d['counts'] == proof['counts']
    tape = record.read_tape(d['tape'])
    source = record.source()
    protocol = record.load(STAGE/'protocol.json')
    radius_rows, parameters, fixed_rows = [], [], []
    epsilons, exponents = [], []
    status_counts, fixed_counts = Counter(), Counter()
    for index, (row, original) in enumerate(zip(tape['rows'], source, strict=True)):
        assert row['parameter_index'] == index and row['source_observations_sha256'] == record.digest(original['observations_K'])
        radius = row['radius']
        epsilon = audit.trace_shape(radius, protocol)
        accepted = radius['accepted']
        status_counts[radius['status']] += 1
        neighbor = radius['adjacent_larger']
        root_wide = 0
        if epsilon is not None:
            epsilons.append(epsilon)
            exponents.append(radius['halving_exponent'])
            assert Q(radius['relative_diameter']) <= Q(protocol['relative_diameter'])
            root_wide = sum(Q(b)-Q(a) > Q(1, 2**112) for a, b in accepted['roots'])
        radius_rows.append({'parameter_index': index, 'status': radius['status'],
                            'epsilon_K': str(epsilon) if epsilon is not None else None,
                            'uniform_data_box_halfwidth_K': radius.get('data_box_halfwidth_K'),
                            'halving_exponent': radius.get('halving_exponent'),
                            'maximum_relative_parameter_diameter': radius.get('relative_diameter'),
                            'radius_trials': len(radius['trials']),
                            'adjacent_larger_status': neighbor['status'] if neighbor else None,
                            'adjacent_larger_reason': neighbor['reason'] if neighbor else None,
                            'adjacent_larger_relative_diameter': neighbor['relative_diameter'] if neighbor else None,
                            'root_families_wider_than_point_target': root_wide})
        for name in record.NAMES:
            pair = accepted['parameters'][name] if accepted is not None else [None, None]
            if accepted is not None:
                lo, hi, truth = Q(pair[0]), Q(pair[1]), Q(original['parameters'][name])
                assert 0 < lo <= truth <= hi and (hi-lo)/lo <= Q(protocol['relative_diameter'])
            parameters.append({'parameter_index': index, 'parameter': name, 'unit': 'J/K' if name.startswith('C') else 'W/K',
                               'status': radius['status'], 'lower': pair[0], 'upper': pair[1]})
        for budget_index, (budget, value) in enumerate(zip(protocol['fixed_comparison_budgets_K'], row['fixed'], strict=True), 1):
            old = original['inversions'][budget_index]
            fixed_counts[budget, value['status'], value.get('reason', '')] += 1
            fixed_rows.append({'parameter_index': index, 'data_box_halfwidth_K': budget,
                               'old_status': old['status'], 'old_reason': old.get('reason'),
                               'new_status': value['status'], 'new_reason': value.get('reason'),
                               'new_naive_hankel_lower': value['naive_hankel_determinant'][0],
                               'new_naive_hankel_upper': value['naive_hankel_determinant'][1]})
    assert len(radius_rows) == 1328 and len(parameters) == 7968 and len(fixed_rows) == 2656
    assert dict(status_counts) == d['counts']['radius_status_counts']
    assert proof['positive_uniform_radii_checked'] == len(epsilons)
    payloads = {'noise-radius-radii.csv': csv_bytes(radius_rows), 'noise-radius-parameters.csv': csv_bytes(parameters),
                'noise-radius-fixed-budgets.csv': csv_bytes(fixed_rows)}
    old_study = record.load(record.PARENT/'results/study.json')
    lineage = {'version': record.VERSION, 'scientific_pins': scientific,
               'parent_study': {'path': str((record.PARENT/'results/study.json').relative_to(OWNER)), 'sha256': record.sha(record.PARENT/'results/study.json')},
               'parent_tape': {'path': str((record.PARENT/old_study['tape']['path']).relative_to(OWNER)), 'sha256': old_study['tape']['gzip_sha256']},
               'noise_tape': {'path': str((STAGE/d['tape']['path']).relative_to(OWNER)), 'sha256': d['tape']['gzip_sha256']},
               'shared_arithmetic': {'path': str((record.PARENT/'interval.py').relative_to(OWNER)), 'sha256': record.sha(record.PARENT/'interval.py')},
               'source_readings_are_new_measurements': False, 'source_reading_boxes_reused_in_place': 9296,
               'physical_validation': False}
    summary = {'status': 'PASS', 'scientific_pins': scientific, 'counts': d['counts'],
               'positive_radius_cards': len(epsilons), 'epsilon_range_K': None if not epsilons else [str(min(epsilons)), str(max(epsilons))],
               'epsilon_range_display_K': None if not epsilons else [display(min(epsilons)), display(max(epsilons))],
               'halving_exponent_range': None if not exponents else [min(exponents), max(exponents)],
               'certified_inverse_boxes_checked': proof['certified_inverse_boxes_checked'],
               'root_families_wider_than_point_target': proof['accepted_root_families_wider_than_point_target'],
               'accepted_naive_determinant_crossings': proof['accepted_naive_determinant_boxes_crossing_zero'],
               'CSV': {name: {'sha256': hashlib.sha256(body).hexdigest(), 'rows': len(radius_rows) if 'radii' in name else len(parameters) if 'parameters' in name else len(fixed_rows)} for name, body in payloads.items()},
               'CSV_cells': sum(len(row) for row in radius_rows+parameters+fixed_rows),
               'lineage_sha256': record.digest(lineage), 'maximal_noise_tolerance_claimed': False,
               'calibrated_sensor_precision_requirement': False, 'physical_validation': False}
    return summary, payloads, lineage


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    summary, payloads, lineage = analyze()
    for name, value in [('noise-radius-analysis.json', summary), ('noise-radius-lineage.json', lineage)]:
        if args.check:
            assert (OUT/name).read_bytes() == record.encoded(value)
        else:
            record.write(OUT/name, value)
    for name, raw in payloads.items():
        if args.check:
            assert (OUT/name).read_bytes() == raw
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print(record.encoded({'status': 'PASS', 'positive_radius_cards': summary['positive_radius_cards'], 'epsilon_range_K': summary['epsilon_range_K'],
                          'CSV_cells': summary['CSV_cells']}).decode(), end='')
