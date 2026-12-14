"""Independent state determinants and positive-parameter set reconstruction.

No primary physics, inverse, design or study module is imported.
"""
import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations
import record

NAMES = ('Cc', 'Cs', 'Cm', 'k', 'g')
FACTS = ('known_sensor_branch_time', 'known_sensor_capacity', 'known_sensor_capacity_and_coupling')


def require(x, reason):
    if not x: raise ValueError(reason)


def add(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else Q(0))+(b[i] if i < len(b) else Q(0)) for i in range(n)]


def mul(a, b):
    c = [Q(0)]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b): c[i+j] += x*y
    return c


def determinant(p, h):
    a, b, c, k, g = (p[n] for n in NAMES)
    matrix = [[[k, a], [-k], [Q(0)]], [[-k], [k+h+g, b], [-g]], [[Q(0)], [-g], [g, c]]]
    out = [Q(0)]*4
    for perm in permutations(range(3)):
        inversions = sum(perm[i] > perm[j] for i in range(3) for j in range(i+1, 3)); term = [Q((-1)**inversions)]
        for i in range(3): term = mul(term, matrix[i][perm[i]])
        out = add(out, term)
    return [value/(k*g) for value in out]


def signature(p):
    # h appears in only one matrix entry, so the determinant is affine in h.
    zero, one = determinant(p, Q(0)), determinant(p, Q(1))
    return [[a, b-a] for a, b in zip(zero, one, strict=True)]


def root(q):
    def integer(n):
        low, high = 0, n+1
        while high-low > 1:
            mid = (low+high)//2
            if mid*mid <= n: low = mid
            else: high = mid
        return low if low*low == n else None
    a, b = integer(q.numerator), integer(q.denominator)
    return None if a is None or b is None else Q(a, b)


def result(status, invariants=None, candidates=(), continuum=None):
    return {'status': status, 'invariants': invariants, 'candidates': list(candidates), 'continuum': continuum}


def continuum_member(family, c):
    total, center, t = family['endpoint_capacity_sum'], family['surface_capacity'], family['time']
    require(0 < c < total, 'independent open family')
    return {'Cc': c, 'Cs': center, 'Cm': total-c, 'k': c/t, 'g': (total-c)/t}


def inverse(first, second, h1, h2):
    require(len(first) == len(second) == 4 and min(h1, h2) > 0, 'independent input domain')
    if first[0] != h1 or second[0] != h2: return result('INCOMPATIBLE_NORMALIZATION')
    if h1 == h2: return result('INSUFFICIENT_DISTINCT_COOLING' if first == second else 'INCOMPATIBLE_REPEATED_COOLING')
    if first[3] != second[3]: return result('INCOMPATIBLE_SHARED_CUBIC')
    trace = (second[1]-first[1])/(h2-h1); product = (second[2]-first[2])/(h2-h1)
    if min(trace, product, first[3]) <= 0: return result('INCOMPATIBLE_POSITIVITY')
    delta = trace**2-4*product
    if delta < 0: return result('INCOMPATIBLE_BRANCH_ROOTS')
    sqrt = root(delta)
    if sqrt is None: return result('UNRESOLVED_NONRATIONAL_ROOTS', {'root_sum': trace, 'root_product': product, 'discriminant': delta})
    lower, upper = (trace-sqrt)/2, (trace+sqrt)/2
    center = first[3]/product; endpoints = first[1]-h1*trace-center; mixed = first[2]-h1*product-center*trace
    inv = {'root_sum': trace, 'root_product': product, 'discriminant': delta, 'roots': [lower, upper],
           'surface_capacity': center, 'endpoint_capacity_sum': endpoints, 'weighted_endpoint_capacity': mixed}
    if min(lower, center, endpoints) <= 0: return result('INCOMPATIBLE_POSITIVITY', inv)
    if lower == upper:
        if mixed != lower*endpoints: return result('INCOMPATIBLE_REPEATED_ROOT', inv)
        family = {'time': lower, 'surface_capacity': center, 'endpoint_capacity_sum': endpoints, 'core_capacity_open_interval': [Q(0), endpoints]}
        return result('CONTINUUM', inv, continuum=family)
    candidates = []
    for core, sensor in [(lower, upper), (upper, lower)]:
        # Cramer's rule for [[1,1],[sensor,core]]*[Cc,Cm]=[S,J].
        det = core-sensor; Cc = (endpoints*core-mixed)/det; Cm = (mixed-endpoints*sensor)/det
        p = {'Cc': Cc, 'Cs': center, 'Cm': Cm, 'k': Cc/core, 'g': Cm/sensor}
        if min(p.values()) <= 0: return result('INCOMPATIBLE_POSITIVITY', inv)
        if determinant(p, h1) != first or determinant(p, h2) != second: return result('INCOMPATIBLE_RECONSTRUCTION', inv)
        candidates.append(p)
    candidates.sort(key=lambda p: tuple(p[n] for n in NAMES))
    return result('TWO_CANDIDATES', inv, candidates)


def constrained(base, known):
    def match(p):
        quantities = {'branch_time': p['Cm']/p['g'], 'sensor_capacity': p['Cm'], 'sensor_coupling': p['g']}
        return all(quantities[k] == v for k, v in known.items())
    if base['status'] == 'TWO_CANDIDATES':
        kept = [p for p in base['candidates'] if match(p)]
        return result({0: 'INCOMPATIBLE_SENSOR_FACTS', 1: 'UNIQUE_GIVEN_SENSOR_FACTS', 2: 'TWO_CANDIDATES'}[len(kept)], candidates=kept)
    if base['status'] == 'CONTINUUM':
        family = base['continuum']; t = family['time']; total = family['endpoint_capacity_sum']
        if 'branch_time' in known and known['branch_time'] != t: return result('INCOMPATIBLE_SENSOR_FACTS')
        possible_cm = known.get('sensor_capacity')
        if possible_cm is None and 'sensor_coupling' in known: possible_cm = known['sensor_coupling']*t
        if possible_cm is None: return result('CONTINUUM', continuum=family)
        if not 0 < possible_cm < total: return result('INCOMPATIBLE_SENSOR_FACTS')
        p = continuum_member(family, total-possible_cm)
        return result('UNIQUE_GIVEN_SENSOR_FACTS', candidates=[p]) if match(p) else result('INCOMPATIBLE_SENSOR_FACTS')
    return result('NOT_EVALUATED_BASE_'+base['status'])


def make_case(case, inputs):
    p = case['source_parameters']; h1, h2 = case['cooling_W_K']; pair = [determinant(p, h1), determinant(p, h2)]
    base = inverse(*pair, h1, h2); members = []; conditioned = {name: None for name in FACTS}; membership = None
    if base['status'] in ['TWO_CANDIDATES', 'CONTINUUM']:
        if base['status'] == 'TWO_CANDIDATES':
            members = base['candidates']; membership = p in members
        else:
            family = base['continuum']; membership = continuum_member(family, p['Cc']) == p
            members = [continuum_member(family, family['endpoint_capacity_sum']*Q(f)) for f in inputs['continuum_witness_core_fractions_of_endpoint_sum']]
        require(membership, 'independent source membership')
        facts = [{'branch_time': p['Cm']/p['g']}, {'sensor_capacity': p['Cm']}, {'sensor_capacity': p['Cm'], 'sensor_coupling': p['g']}]
        for name, known in zip(FACTS, facts, strict=True): conditioned[name] = {'hypothetical_independent_exact_facts': known, 'inverse': constrained(base, known)}
    witnesses = []; reference_signature = signature(p) if members else None
    for q in members:
        require(min(q.values()) > 0, 'positive alias')
        sig = signature(q); require(sig == reference_signature, 'independent all-h determinant identity')
        witnesses.append({'parameters': q, 'all_h_signature': sig})
    if base['status'] == 'TWO_CANDIDATES':
        values = []
        for q in base['candidates']:
            # Core/heat DC cofactor divided by the full determinant.
            k, g = q['k'], q['g']; cofactor = (k+h1+g)*g-g*g
            values.append(cofactor/(k*g*h1))
        dc = {'status': 'FINITE_CANDIDATES', 'values_K_W': values, 'different_core_DC': len(set(values)) > 1}
    elif base['status'] == 'CONTINUUM':
        f = base['continuum']; dc = {'status': 'OPEN_UNBOUNDED_RANGE', 'lower_open_K_W': 1/h1+f['time']/f['endpoint_capacity_sum'], 'upper': 'unbounded'}
    else: dc = {'status': 'NOT_EVALUATED'}
    x, y = p['Cc']/p['k'], p['Cm']/p['g']
    return dict(case, transfer_denominators=pair, inverse=base, source_in_recovered_set=membership, alias_witnesses=witnesses,
        conditional_sensor_facts=conditioned, hidden_core_DC=dc, diagnostics={'cooling_difference_amplification': None if h1 == h2 else (h1+h2)/abs(h1-h2),
        'branch_separation_amplification': None if x == y else (x+y)/abs(x-y), 'sensor_capacity_is_additional_storage': True})


def validate(study, freeze):
    record.checked(freeze); inputs = record.load(record.HERE/'inputs.json'); cases = []
    C, h = Q(inputs['source_total_core_surface_capacity_J_K']), Q(inputs['source_base_cooling_W_K'])
    for fraction in map(Q, inputs['core_fractions']):
        for conductance in map(Q, inputs['core_surface_conductance_W_K']):
            for mass_ratio in map(Q, inputs['sensor_to_core_capacity_ratios']):
                for time_ratio in map(Q, inputs['sensor_to_core_branch_time_ratios']):
                    core, surface = C*fraction, C-C*fraction; sensor = mass_ratio*core
                    coupling = mass_ratio*conductance/time_ratio
                    sid = 'f'+str(fraction)+'-k'+str(conductance)+'-m'+str(mass_ratio)+'-r'+str(time_ratio)
                    for ratio in map(Q, inputs['second_cooling_ratios']):
                        case = {'case_id': sid+'-h'+str(ratio), 'system_id': sid,
                            'design': {'core_fraction': fraction, 'sensor_capacity_ratio': mass_ratio, 'sensor_time_ratio': time_ratio, 'second_cooling_ratio': ratio},
                            'source_parameters': {'Cc': core, 'Cs': surface, 'Cm': sensor, 'k': conductance, 'g': coupling}, 'cooling_W_K': [h, ratio*h]}
                        cases.append(make_case(case, inputs))
    counts = {'systems': len({c['system_id'] for c in cases}), 'cases': len(cases),
        'inverse_statuses': dict(Counter(c['inverse']['status'] for c in cases)),
        'conditional_statuses': {name: dict(Counter('NOT_EVALUATED_INSUFFICIENT_COOLING' if c['conditional_sensor_facts'][name] is None else c['conditional_sensor_facts'][name]['inverse']['status'] for c in cases)) for name in FACTS},
        'source_membership_checks': sum(c['source_in_recovered_set'] is True for c in cases), 'alias_witnesses': sum(len(c['alias_witnesses']) for c in cases),
        'finite_core_DC_disagreements': sum(c['hidden_core_DC'].get('different_core_DC', False) for c in cases),
        'unbounded_ideal_core_DC_families': sum(c['hidden_core_DC']['status'] == 'OPEN_UNBOUNDED_RANGE' for c in cases)}
    expected = {'version': record.VERSION, 'freeze_sha256': freeze, 'source_binding_sha256': record.sha(record.HERE/'source-binding.json'),
        'status': 'PASS', 'cases': cases, 'counts': counts, 'new_measurements': 0, 'physical_parameters_identified': False,
        'physical_validation': False, 'full_electrothermal_motion_equivalence': False, 'operating_authority': 'none'}
    require(record.encoded(study) == record.encoded(expected), 'complete independent determinant/inverse report')
    # Each forward signature is exactly reconstructed from determinants at h=0,1.
    return {'version': record.VERSION, 'status': 'PASS', 'counts': counts, 'freeze_sha256': freeze,
        'registered_forward_state_determinants': 2*len(cases), 'source_all_h_signature_determinants': 2*counts['source_membership_checks'],
        'alias_all_h_signature_determinants': 2*counts['alias_witnesses'], 'source_membership_checks': counts['source_membership_checks'],
        'inverse_candidate_roundtrip_state_determinants': 4*counts['inverse_statuses'].get('TWO_CANDIDATES', 0),
        'primary_physics_inverse_or_design_imported': False, 'physical_validation': False,
        'scope': 'Independent matrix/determinant and inverse arithmetic under shared written topology;not independent observations or a formal proof assistant.'}


def main():
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['capture', 'replay']); p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256', required=True); p.add_argument('--audit-sha256'); a = p.parse_args(); path = record.HERE/'results/audit.json'
    if a.mode == 'capture' and path.exists(): raise ValueError('preserve first audit')
    require(record.sha(record.HERE/'results/study.json') == a.study_sha256, 'external study mismatch')
    if a.mode == 'replay': require(record.sha(path) == a.audit_sha256, 'external audit mismatch')
    result = dict(validate(record.load(record.HERE/'results/study.json'), a.freeze_sha256), study_sha256=a.study_sha256)
    if a.mode == 'capture': record.write(path, result)
    else: require(path.read_bytes() == record.encoded(result), 'exact audit replay')
    print({'mode': a.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': record.sha(path)})


if __name__ == '__main__': main()
