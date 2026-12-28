"""Exact necessary/sufficient comparisons and every literal observation center."""
import argparse
from collections import Counter
import csv
from decimal import Decimal as D, localcontext, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as Q
import gzip
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/scale-obstruction-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
import record
import audit

PINS = {'freeze.json': '54edebc2e9bfb96d516f70448b3150f99858cd69efcd531e6a5456badac5fe2a',
        'results/study.json': '9e01420ec53e733b8a63f587e6d7361243bcd405d9a23fe17566e9a1d643e719',
        'results/audit.json': '7337161a537d1d102d90b72aec1296f138c286cf356ee908ad72f06471758e2d'}


def pins():
    for name, pin in PINS.items():
        assert record.sha(STAGE/name) == pin
    record.checked(PINS['freeze.json'])
    return PINS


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
    pins()
    study, proof = [record.load(STAGE/'results'/name) for name in ['study.json', 'audit.json']]
    assert proof['status'] == 'PASS' and proof['study_sha256'] == PINS['results/study.json']
    tape = record.read_tape(study['tape'])
    cards, noise = record.source()
    p = record.load(STAGE/'protocol.json')
    actual = audit.evaluate(study, tape, cards, noise, p, PINS['freeze.json'])
    assert all(proof[k] == v for k, v in actual.items())
    barriers, roles, centers = [], [], []
    groups = {e: Counter() for e in p['fixed_comparison_budgets_K']}
    lower, upper, ratios, probes = [], [], [], []
    for row in tape['rows']:
        i = row['parameter_index']
        a, b = map(Q, row['necessary_barrier_interval_K'])
        sufficient = Q(row['old_sufficient_radius_K'])
        lower.append(a)
        upper.append(b)
        ratios.append(a/sufficient)
        probes.append(Q(row['probe']['epsilon_K']))
        barriers.append({'parameter_index': i, 'barrier_lower_K': str(a), 'barrier_upper_K': str(b),
                         'old_sufficient_radius_K': str(sufficient), 'probe_epsilon_K': row['probe']['epsilon_K'],
                         'probe_scale': row['probe']['scale'], 'strict_barrier_unattained': True})
        for label, value in [('fixed-'+str(j), v) for j, v in enumerate(row['fixed'])]+[('probe', row['probe'])]:
            if label != 'probe':
                groups[value['epsilon_K']][value['status']] += 1
            roles.append({'parameter_index': i, 'role': label, 'error_halfwidth_K': value['epsilon_K'],
                          'status': value['status'], 'scale': value.get('scale'),
                          'minimum_relative_diameter': value.get('minimum_relative_diameter'),
                          'maximum_residual_bound_K': value.get('maximum_residual_bound_K'),
                          'interval_scale_cap': value.get('interval_scale_cap')})
            if value['status'] == 'REFUTED_UNIFORM_PARAMETER_BOX':
                for j, (c, r) in enumerate(zip(value['centers_K'], value['cover_radii_K'], strict=True)):
                    centers.append({'parameter_index': i, 'role': label, 'sample_index': j, 'time_s': j,
                                    'center_K': c, 'cover_radius_K': r, 'error_halfwidth_K': value['epsilon_K']})
    payloads, csv_meta = {}, {}
    for name, rows in [('barriers', barriers), ('roles', roles), ('centers', centers)]:
        raw = csv_bytes(rows)
        filename = 'scale-obstruction-'+name+'.csv.gz'
        packed = gzip.compress(raw, mtime=0)
        payloads[filename] = packed
        csv_meta[filename] = {'sha256': hashlib.sha256(packed).hexdigest(), 'canonical_sha256': hashlib.sha256(raw).hexdigest(),
                              'canonical_bytes': len(raw), 'rows': len(rows), 'cells': sum(len(row) for row in rows)}
    parent_study = record.load(record.PARENT/'results/study.json')
    finite = record.OWNER/'successors/finite-thermal-inverse-v1'
    old_study = record.load(finite/'results/study.json')
    paths = {'parent_study': record.PARENT/'results/study.json', 'parent_audit': record.PARENT/'results/audit.json',
             'parent_tape': record.PARENT/parent_study['tape']['path'], 'finite_study': finite/'results/study.json',
             'finite_audit': finite/'results/audit.json', 'finite_tape': finite/old_study['tape']['path'],
             'new_tape': STAGE/study['tape']['path']}
    lineage = {'version': record.VERSION, 'scientific_pins': PINS,
               'bindings': {k: {'path': str(v.relative_to(OWNER)), 'sha256': record.sha(v)} for k, v in paths.items()},
               'old_reading_boxes_reused': 9296, 'new_forward_synthesis': False, 'new_measurements': 0, 'physical_validation': False}
    summary = {'status': 'PASS', 'scientific_pins': PINS, **actual,
               'fixed_groups': [{'error_halfwidth_K': e, 'roles': sum(v.values()), 'statuses': dict(v)} for e, v in groups.items()],
               'barrier_range_K': [str(min(lower)), str(max(upper))],
               'barrier_range_display_K': [display(min(lower)), display(max(upper))],
               'probe_epsilon_range_display_K': [display(min(probes)), display(max(probes))],
               'minimum_necessary_to_sufficient_ratio_lower_display': display(min(ratios)),
               'maximum_necessary_to_sufficient_ratio_lower_display': display(max(ratios)),
               'CSV': csv_meta, 'lineage_sha256': record.digest(lineage),
               'uniform_box_refutation_is_not_point_estimation_impossibility': True,
               'maximum_true_noise_tolerance_identified': False, 'physical_validation': False}
    return summary, payloads, lineage


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    summary, payloads, lineage = analyze()
    for name, value in [('scale-obstruction-analysis.json', summary), ('scale-obstruction-lineage.json', lineage)]:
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
    print(record.encoded({'status': 'PASS', 'counts': summary['counts'], 'fixed_groups': summary['fixed_groups'],
                         'barrier_range_display_K': summary['barrier_range_display_K'], 'CSV_rows': sum(x['rows'] for x in summary['CSV'].values()),
                         'CSV_cells': sum(x['cells'] for x in summary['CSV'].values())}).decode(), end='')
