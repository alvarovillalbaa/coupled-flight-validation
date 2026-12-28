"""Deterministic exact loading-sensor tables; no new inverse calculation."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; OUT = OWNER/'docs/results/2026/11-19'; STAGE = OWNER/'successors/sensor-loading-v1'
sys.path.insert(0, str(STAGE)); import record
FREEZE = '8c22b5296cb65270db0d2f183d02f2f47d33e683850e897e70491b59508592bd'
STUDY = 'f1da7e07e8d1d44fcc6cdaf939322e27b4a2cbd55319062901ba5c2b736b8da3'
AUDIT = '1aba323064db75a3c150b9be0f520c675bd022cc167ce21194d8e34a7ad363b7'


def display(q, upper=False, places=9):
    scale = 10**places; integer = -((-q.numerator*scale)//q.denominator) if upper else q.numerator*scale//q.denominator
    sign = '-' if integer < 0 else ''; integer = abs(integer)
    return sign+str(integer//scale)+'.'+str(integer%scale).zfill(places)


def csv_bytes(rows):
    f = io.StringIO(newline=''); writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n'); writer.writeheader(); writer.writerows(rows)
    return f.getvalue().encode()


def analyze():
    record.checked(FREEZE)
    assert record.sha(STAGE/'results/study.json') == STUDY and record.sha(STAGE/'results/audit.json') == AUDIT
    s = record.load(STAGE/'results/study.json'); a = record.load(STAGE/'results/audit.json'); assert a['study_sha256'] == STUDY
    cases = []; witnesses = []; facts = []
    for c in s['cases']:
        p = c['source_parameters']; inv = c['inverse']; dc = c['hidden_core_DC']
        row = {'case_id': c['case_id'], 'system_id': c['system_id'], **{n+'_exact': str(p[n]) for n in ['Cc', 'Cs', 'Cm', 'k', 'g']},
            'h1_W_K_exact': str(c['cooling_W_K'][0]), 'h2_W_K_exact': str(c['cooling_W_K'][1]), 'inverse_status': inv['status'],
            'finite_candidate_count': len(inv['candidates']), 'continuum_present': inv['continuum'] is not None,
            'source_in_recovered_set': '' if c['source_in_recovered_set'] is None else c['source_in_recovered_set'],
            'cooling_amplification_exact': '' if c['diagnostics']['cooling_difference_amplification'] is None else str(c['diagnostics']['cooling_difference_amplification']),
            'branch_separation_amplification_exact': '' if c['diagnostics']['branch_separation_amplification'] is None else str(c['diagnostics']['branch_separation_amplification']),
            'hidden_core_DC_status': dc['status'], 'core_DC_finite_K_W_exact': ';'.join(map(str, dc.get('values_K_W', []))),
            'core_DC_lower_open_K_W_exact': '' if 'lower_open_K_W' not in dc else str(dc['lower_open_K_W']),
            'core_DC_upper': dc.get('upper', '')}
        cases.append(row)
        for index, w in enumerate(c['alias_witnesses']):
            witnesses.append({'case_id': c['case_id'], 'witness_index': index, **{n+'_exact': str(w['parameters'][n]) for n in ['Cc', 'Cs', 'Cm', 'k', 'g']},
                'all_h_signature_exact': json.dumps([[str(v) for v in pair] for pair in w['all_h_signature']], separators=(',', ':'))})
        for name, item in c['conditional_sensor_facts'].items():
            r = None if item is None else item['inverse']
            facts.append({'case_id': c['case_id'], 'fact_set': name,
                'assumed_facts_exact': '' if item is None else json.dumps({k: str(v) for k, v in item['hypothetical_independent_exact_facts'].items()}, sort_keys=True, separators=(',', ':')),
                'status': 'NOT_EVALUATED_INSUFFICIENT_COOLING' if r is None else r['status'],
                'finite_candidate_count': 0 if r is None else len(r['candidates']), 'continuum_present': False if r is None else r['continuum'] is not None,
                'unique_matches_authored_source': '' if r is None or len(r['candidates']) != 1 else r['candidates'][0] == p})
    tables = {'sensor-loading-cases.csv': cases, 'sensor-loading-witnesses.csv': witnesses, 'sensor-loading-facts.csv': facts}
    payloads = {n: csv_bytes(rows) for n, rows in tables.items()}
    example = s['cases'][0]; assert example['case_id'] == 'f1/4-k6-m1/100-r1/2-h1/2'
    values = sorted(example['hidden_core_DC']['values_K_W'])
    result = {'version': record.VERSION, 'status': 'PASS', 'pins': {'freeze': FREEZE, 'study': STUDY, 'audit': AUDIT}, 'counts': s['counts'],
        'audit_determinants': {k: v for k, v in a.items() if k.endswith('_determinants')},
        'first_case_example_selected_after_capture': {'case_id': example['case_id'], 'source_parameters': example['source_parameters'],
            'candidates': example['inverse']['candidates'], 'h1_W_K': example['cooling_W_K'][0], 'core_DC_sorted_K_W_exact': values,
            'core_DC_sorted_K_W_out9': [[display(v), display(v, upper=True)] for v in values]},
        'conditioning': {'cooling_indicators': sorted({c['diagnostics']['cooling_difference_amplification'] for c in s['cases'] if c['diagnostics']['cooling_difference_amplification'] is not None}),
            'branch_indicators': sorted({c['diagnostics']['branch_separation_amplification'] for c in s['cases'] if c['diagnostics']['branch_separation_amplification'] is not None}),
            'full_condition_number_or_physical_uncertainty': False},
        'CSV': {n: {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw), 'rows': len(tables[n])} for n, raw in payloads.items()},
        'all_conditional_unique_candidates_match_authored_source': all(r['unique_matches_authored_source'] is not False for r in facts),
        'new_measurements': 0, 'physical_validation': False, 'full_electrothermal_motion_equivalence': False}
    return result, tables, payloads


def main():
    p = argparse.ArgumentParser(); p.add_argument('--check', action='store_true'); args = p.parse_args(); result, tables, payloads = analyze()
    payloads['sensor-loading-analysis.json'] = record.encoded(result)
    for n, raw in payloads.items():
        if args.check: assert (OUT/n).read_bytes() == raw, n
        else:
            with (OUT/n).open('xb') as f: f.write(raw)
    print({'status': 'PASS', 'tables': {n: len(rows) for n, rows in tables.items()}, 'CSV_cells': sum(len(r) for rows in tables.values() for r in rows)})


if __name__ == '__main__': main()
