"""Write-once loading-sensor matrix and exact replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import record
import model

FACTS = ('known_sensor_branch_time', 'known_sensor_capacity', 'known_sensor_capacity_and_coupling')


def case_result(case, inputs):
    p = case['source_parameters']; h1, h2 = case['cooling_W_K']; P1, P2 = model.forward(p, h1), model.forward(p, h2)
    base = model.inverse(P1, P2, h1, h2); witnesses = []; conditionals = {name: None for name in FACTS}; membership = None
    if base['status'] in ['TWO_CANDIDATES', 'CONTINUUM']:
        if base['status'] == 'TWO_CANDIDATES':
            alternatives = base['candidates']; membership = p in alternatives
        else:
            inv = base['continuum']; membership = model.member(inv, p['Cc']) == p
            alternatives = [model.member(inv, inv['endpoint_capacity_sum']*Q(f)) for f in inputs['continuum_witness_core_fractions_of_endpoint_sum']]
        if not membership: raise ValueError('source not in recovered set')
        for candidate in alternatives:
            sig = model.signature(candidate)
            if sig != model.signature(p): raise ValueError('all-h alias certificate')
            witnesses.append({'parameters': candidate, 'all_h_signature': sig})
        facts = [{'branch_time': p['Cm']/p['g']}, {'sensor_capacity': p['Cm']}, {'sensor_capacity': p['Cm'], 'sensor_coupling': p['g']}]
        for name, known in zip(FACTS, facts, strict=True):
            conditionals[name] = {'hypothetical_independent_exact_facts': known, 'inverse': model.constrained(base, known)}
    x, y = p['Cc']/p['k'], p['Cm']/p['g']
    return dict(case, transfer_denominators=[P1, P2], inverse=base, source_in_recovered_set=membership,
        alias_witnesses=witnesses, conditional_sensor_facts=conditionals, hidden_core_DC=model.core_dc(base, h1),
        diagnostics={'cooling_difference_amplification': None if h1 == h2 else (h1+h2)/abs(h2-h1),
                     'branch_separation_amplification': None if x == y else (x+y)/abs(x-y),
                     'sensor_capacity_is_additional_storage': True})


def run(protocol, inputs, freeze):
    start = time.monotonic(); cases = []
    for c in model.design(inputs):
        cases.append(case_result(c, inputs))
        if time.monotonic()-start > protocol['phase_wall_seconds']: raise ValueError('phase wall cap')
    counts = {'systems': len({c['system_id'] for c in cases}), 'cases': len(cases),
        'inverse_statuses': dict(Counter(c['inverse']['status'] for c in cases)),
        'conditional_statuses': {name: dict(Counter('NOT_EVALUATED_INSUFFICIENT_COOLING' if c['conditional_sensor_facts'][name] is None else c['conditional_sensor_facts'][name]['inverse']['status'] for c in cases)) for name in FACTS},
        'source_membership_checks': sum(c['source_in_recovered_set'] is True for c in cases),
        'alias_witnesses': sum(len(c['alias_witnesses']) for c in cases),
        'finite_core_DC_disagreements': sum(c['hidden_core_DC'].get('different_core_DC', False) for c in cases),
        'unbounded_ideal_core_DC_families': sum(c['hidden_core_DC']['status'] == 'OPEN_UNBOUNDED_RANGE' for c in cases)}
    return {'version': record.VERSION, 'freeze_sha256': freeze, 'source_binding_sha256': record.sha(record.HERE/'source-binding.json'),
        'status': 'PASS', 'cases': cases, 'counts': counts, 'new_measurements': 0, 'physical_parameters_identified': False,
        'physical_validation': False, 'full_electrothermal_motion_equivalence': False, 'operating_authority': 'none'}


def main():
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True); p.add_argument('--study-sha256'); a = p.parse_args()
    protocol = record.checked(a.freeze_sha256); path = record.HERE/'results/study.json'
    if a.mode == 'capture' and path.exists(): raise ValueError('preserve first study')
    if a.mode == 'replay' and record.sha(path) != a.study_sha256: raise ValueError('external study mismatch')
    result = run(protocol, record.load(record.HERE/'inputs.json'), a.freeze_sha256)
    if a.mode == 'capture': record.write(path, result)
    elif path.read_bytes() != record.encoded(result): raise ValueError('exact study replay')
    print({'mode': a.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': record.sha(path)})


if __name__ == '__main__': main()
