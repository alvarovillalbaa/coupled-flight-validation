"""Postcapture paired-transfer tables; no physical or noisy-data fitting."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; OUT = OWNER/'docs/results/2026/11-19'; STAGE = OWNER/'successors/paired-cooling-v1'
sys.path.insert(0, str(STAGE)); import records
FREEZE = '6e5a8f0fbb03546d8ff21a96d665676582908cf483a393a888abd6d53e04dc90'
STUDY = '026f1170313d3c743e220872295e2bd2385ca986604b0309070b4b28c6895ba3'
AUDIT = '490ff2e755baa0fe0f33202e099c3ba5f10a8a1f93b24d4797b6574b4553936d'


def csv_bytes(rows):
    stream = io.StringIO(newline=''); writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader(); writer.writerows(rows)
    return stream.getvalue().encode()


def analyze():
    records.checked(FREEZE); assert records.sha(STAGE/'results/study.json') == STUDY and records.sha(STAGE/'results/audit.json') == AUDIT
    study = records.load(STAGE/'results/study.json'); audit = records.load(STAGE/'results/audit.json')
    assert study['status'] == audit['status'] == 'PASS' and audit['study_sha256'] == STUDY
    rows = []; inverses = []; summary = []
    for raw in study['rows']:
        identity = {k: raw[k] for k in ('system_id', 'cooling_ratio_exact', 'variant', 'relative_second_cubic_change_exact')}
        result = raw['result']; recovered = result['parameters']
        row = dict(identity, h1_W_K_exact=raw['h1_W_K_exact'], h2_W_K_exact=raw['h2_W_K_exact'],
                   inverse_status=result['status'], reason='' if result['reason'] is None else result['reason'], collision_control=raw['collision_control'] or '')
        for key, value in raw['authored_system'].items():
            row['authored_'+key] = value; row['recovered_'+key] = '' if recovered is None else recovered[key]
        rows.append(row)
        if recovered is not None:
            c = result['certificate']
            inverses.append({**identity, **recovered, 'collision_control': raw['collision_control'] or '',
                             **{k: c[k] for k in ('negative_nondegeneracy_B_exact', 'cooling_difference_amplification_exact',
                               'tau_numerator_cancellation_indicator_exact', 'tau_denominator_cancellation_indicator_exact')}})
    for ratio in records.load(STAGE/'inputs.json')['second_cooling_ratios_exact']:
        selected = [r for r in rows if r['cooling_ratio_exact'] == ratio]; counts = Counter(r['inverse_status'] for r in selected)
        summary.append({'cooling_ratio_exact': ratio, 'cases': len(selected), 'EXACT_MODEL_UNIQUE': counts['EXACT_MODEL_UNIQUE'],
                        'INSUFFICIENT_DISTINCT_COOLING': counts['INSUFFICIENT_DISTINCT_COOLING'], 'PAIR_OUTSIDE_MODEL': counts['PAIR_OUTSIDE_MODEL'],
                        'difference_amplification_exact': '' if Q(ratio) == 1 else str((1+Q(ratio))/abs(Q(ratio)-1))})
    example = next(r for r in study['rows'] if (r['system_id'], r['cooling_ratio_exact'], r['variant']) == ('g12-t100-a3_5', '2', 'clean'))
    tables = {'paired-cooling-cases.csv': rows, 'paired-cooling-inverses.csv': inverses, 'paired-cooling-summary.csv': summary}
    payloads = {name: csv_bytes(values) for name, values in tables.items()}
    analysis = {'version': records.VERSION, 'status': 'PASS', 'pins': {'freeze': FREEZE, 'study': STUDY, 'audit': AUDIT},
                'counts': study['counts'], 'independent_counts': audit['counts'], 'display': summary,
                'postcapture_exact_example': example,
                'maximum_tau_denominator_cancellation_indicator_exact': str(max(Q(r['tau_denominator_cancellation_indicator_exact']) for r in inverses)),
                'CSV': {name: {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(tables[name])} for name, raw in payloads.items()},
                'source_capacity_fraction_is_not_an_inverse_input': True, 'all_refused_and_uninformative_parameters_stay_null': True,
                'exact_coefficient_certificate_is_not_a_robust_calibration_estimator': True,
                'amplification_diagnostics_are_not_physical_uncertainty_or_full_condition_numbers': True,
                'new_measurements': 0, 'physical_parameters_identified': False, 'physical_validation': False, 'operating_authority': 'none'}
    return analysis, tables, payloads


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    analysis, tables, payloads = analyze(); payloads['paired-cooling-analysis.json'] = records.encoded(analysis)
    for name, raw in payloads.items():
        assert len(raw) <= 4194304
        if args.check:
            assert (OUT/name).read_bytes() == raw, name
        else:
            with (OUT/name).open('xb') as stream:
                stream.write(raw)
    print({'status': 'PASS', 'CSV_rows': sum(map(len, tables.values())), 'CSV_cells': sum(len(r) for rows in tables.values() for r in rows),
           'summary': analysis['display'], 'max_tau_denominator_indicator': analysis['maximum_tau_denominator_cancellation_indicator_exact']})


if __name__ == '__main__':
    main()
