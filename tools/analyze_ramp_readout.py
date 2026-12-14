"""Complete finite-ramp source slots, sample differences and error-box views."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import io
from pathlib import Path
import sys
OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/finite-ramp-readout-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE))
import records
FREEZE = '52e4ad96f6ff8c33b4c9186641ad4f243e9c1f7f9408d8c68a8e6af57fa3d804'
STUDY = 'a423bffa646a1221f08632da03b1aafa2b8d0f5cc446a1b81f3eaacf5f905973'
AUDIT = 'aa67afe8542b94f78cd510f342d82b22496cf7b3e1e8a298b07ad02ab154b159'


def outward(value, places=12):
    q = Q(value)
    scale = 10**places
    a = q.numerator * scale // q.denominator
    b = -((-q.numerator * scale) // q.denominator)
    def show(n):
        return ('-' if n < 0 else '') + str(abs(n) // scale) + '.' + str(abs(n) % scale).zfill(places)
    return show(a), show(b)


def analyze():
    records.checked(FREEZE)
    assert records.sha(STAGE / 'results/study.json') == STUDY and records.sha(STAGE / 'results/audit.json') == AUDIT
    s = records.load(STAGE / 'results/study.json')
    parent = records.parent()
    inp = records.load(STAGE / 'inputs.json')
    slots, samples, summaries, ranges = [], [], [], []
    for index, r in enumerate(s['rows']):
        source = parent['slots'][r['parent_slot']]
        clock = Q(r['clock_s'])
        rise = Q(inp['ramp_durations_reference_units'][r['rise_index']])
        gap = r['gap_K']
        row = {'ramp_slot_index': index, 'parent_slot': r['parent_slot'], 'case_id': source['case_id'], 'direction': source['direction'],
               'heat_W': source['heat_W'], 'cooling_before_W_K': source['cooling_before_W_K'], 'cooling_after_W_K': source['cooling_after_W_K'],
               'ramp_reference_units': str(rise), 'clock_s_exact': str(clock), 'ramp_duration_s_exact': str(clock * rise),
               'last_readout_s_exact': str(2 * clock), 'kind': r['kind'], 'gap_lower_K_exact': '' if gap is None else gap[0],
               'gap_upper_K_exact': '' if gap is None else gap[1]}
        row.update({'error_view_' + str(j): status for j, status in enumerate(r['noise'])})
        slots.append(row)
        if r['differences_K'] is not None:
            for j, (tick, bounds) in enumerate(zip(inp['sample_ticks'], r['differences_K'], strict=True)):
                samples.append({'ramp_slot_index': index, 'sample_index': j, 'reference_time_exact': str(Q(tick, 8)),
                                'time_s_exact': str(clock * tick / 8), 'candidate0_minus_candidate1_K_lower': bounds[0],
                                'candidate0_minus_candidate1_K_upper': bounds[1]})
    for ri, rise in enumerate(inp['ramp_durations_reference_units']):
        selected = [r for r in s['rows'] if r['rise_index'] == ri and r['kind'] == 'FINITE_PAIR']
        low = min(Q(r['gap_K'][0]) for r in selected)
        high = max(Q(r['gap_K'][1]) for r in selected)
        ranges.append({'rise_reference_units': rise, 'minimum_gap_lower_exact': str(low), 'maximum_gap_upper_exact': str(high),
                       'minimum_gap_lower_out12': outward(low)[0], 'maximum_gap_upper_out12': outward(high)[1]})
        for bi, allowance in enumerate(inp['absolute_readout_error_K']):
            counts = Counter(r['noise'][bi] for r in selected)
            summaries.append({'rise_reference_units': rise, 'error_allowance_K': allowance, 'finite_pairs': len(selected),
                              'DISJOINT': counts['DISJOINT'], 'OVERLAP': counts['OVERLAP'], 'UNRESOLVED_ARITHMETIC': counts['UNRESOLVED_ARITHMETIC']})
    tables = {'ramp-readout-slots.csv': slots, 'ramp-readout-samples.csv': samples, 'ramp-readout-noise.csv': summaries}
    payloads = {}
    for name, rows in tables.items():
        stream = io.StringIO(newline='')
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
        payloads[name] = stream.getvalue().encode()
    analysis = {'status': 'PASS', 'version': records.VERSION, 'freeze_sha256': FREEZE, 'study_sha256': STUDY, 'audit_sha256': AUDIT,
                'counts': s['counts'], 'finite_pair_noise': summaries, 'finite_pair_gap_ranges_K': ranges,
                'CSV_rows': {name: len(rows) for name, rows in tables.items()}, 'all6912slots_retained': True,
                'noise_budgets_are_authored': True, 'clock_depends_on_declared_candidate_set': True,
                'continuous_maximum_or_optimal_sampling_claimed': False, 'physical_noise_or_actuator_bandwidth_identified': False,
                'physical_validation': False, 'native_model_changed_or_admitted': False}
    return analysis, tables, payloads


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    obj, tables, raw = analyze()
    raw['ramp-readout-analysis.json'] = records.encoded(obj)
    for name, data in raw.items():
        if args.check:
            assert (OUT / name).read_bytes() == data
        else:
            with (OUT / name).open('xb') as f:
                f.write(data)
    print({'status': 'PASS', 'CSV_rows': sum(map(len, tables.values())), 'finite_pair_noise': obj['finite_pair_noise']})
