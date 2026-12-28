"""Exact positive three-node thermal inverse with explicit endpoint ambiguity."""
from fractions import Fraction as Q
from math import isqrt

NAMES = ('Cc', 'Cs', 'Cm', 'k', 'g')


def signature(p):
    if set(p) != set(NAMES) or any(type(p[n]) is not Q or p[n] <= 0 for n in NAMES): raise ValueError('positive exact physical parameters')
    Cc, Cs, Cm, k, g = (p[n] for n in NAMES); x, y = Cc/k, Cm/g
    return [[Q(0), Q(1)], [Cc+Cs+Cm, x+y], [Cs*(x+y)+x*Cm+y*Cc, x*y], [Cs*x*y, Q(0)]]


def forward(p, h):
    if h <= 0: raise ValueError('positive known cooling')
    return [a+b*h for a, b in signature(p)]


def sqrt_exact(q):
    if q < 0: raise ValueError('negative discriminant')
    a, b = isqrt(q.numerator), isqrt(q.denominator)
    return Q(a, b) if a*a == q.numerator and b*b == q.denominator else None


def solution(status, invariants=None, candidates=(), continuum=None):
    return {'status': status, 'invariants': invariants, 'candidates': list(candidates), 'continuum': continuum}


def member(inv, c):
    t, S, Cs = inv['time'], inv['endpoint_capacity_sum'], inv['surface_capacity']
    if not 0 < c < S: raise ValueError('open positive continuum')
    return {'Cc': c, 'Cs': Cs, 'Cm': S-c, 'k': c/t, 'g': (S-c)/t}


def inverse(P1, P2, h1, h2):
    if min(h1, h2) <= 0 or len(P1) != 4 or len(P2) != 4 or any(type(x) is not Q for x in P1+P2): raise ValueError('typed exact transfer/cooling')
    if P1[0] != h1 or P2[0] != h2: return solution('INCOMPATIBLE_NORMALIZATION')
    if h1 == h2: return solution('INSUFFICIENT_DISTINCT_COOLING' if P1 == P2 else 'INCOMPATIBLE_REPEATED_COOLING')
    if P1[3] != P2[3]: return solution('INCOMPATIBLE_SHARED_CUBIC')
    u, v = (P2[1]-P1[1])/(h2-h1), (P2[2]-P1[2])/(h2-h1)
    if u <= 0 or v <= 0 or P1[3] <= 0: return solution('INCOMPATIBLE_POSITIVITY')
    disc = u*u-4*v
    if disc < 0: return solution('INCOMPATIBLE_BRANCH_ROOTS')
    root = sqrt_exact(disc)
    if root is None: return solution('UNRESOLVED_NONRATIONAL_ROOTS', {'root_sum': u, 'root_product': v, 'discriminant': disc})
    x, y = (u-root)/2, (u+root)/2
    Cs = P1[3]/v; S = P1[1]-h1*u-Cs; J = P1[2]-h1*v-Cs*u
    inv = {'root_sum': u, 'root_product': v, 'discriminant': disc, 'roots': [x, y], 'surface_capacity': Cs,
           'endpoint_capacity_sum': S, 'weighted_endpoint_capacity': J}
    if min(x, Cs, S) <= 0: return solution('INCOMPATIBLE_POSITIVITY', inv)
    if x == y:
        if J != x*S: return solution('INCOMPATIBLE_REPEATED_ROOT', inv)
        family = {'time': x, 'surface_capacity': Cs, 'endpoint_capacity_sum': S, 'core_capacity_open_interval': [Q(0), S]}
        for fraction in [Q(1, 4), Q(1, 2), Q(3, 4)]:
            p = member(family, S*fraction)
            if forward(p, h1) != P1 or forward(p, h2) != P2: raise ValueError('continuum reconstruction')
        return solution('CONTINUUM', inv, continuum=family)
    candidates = []
    for core_time, sensor_time in [(x, y), (y, x)]:
        Cc = (J-core_time*S)/(sensor_time-core_time); Cm = S-Cc
        p = {'Cc': Cc, 'Cs': Cs, 'Cm': Cm, 'k': Cc/core_time, 'g': Cm/sensor_time}
        if min(p.values()) <= 0: return solution('INCOMPATIBLE_POSITIVITY', inv)
        if forward(p, h1) != P1 or forward(p, h2) != P2: return solution('INCOMPATIBLE_RECONSTRUCTION', inv)
        candidates.append(p)
    candidates.sort(key=lambda p: tuple(p[n] for n in NAMES))
    if candidates[0] == candidates[1]: raise ValueError('distinct root duplicate')
    return solution('TWO_CANDIDATES', inv, candidates)


def constrained(base, facts):
    allowed = {'branch_time', 'sensor_capacity', 'sensor_coupling'}
    if not facts or not set(facts) <= allowed or any(x <= 0 for x in facts.values()): raise ValueError('positive named sensor facts')
    if base['status'] == 'INSUFFICIENT_DISTINCT_COOLING': return solution('NOT_EVALUATED_INSUFFICIENT_COOLING')
    def fits(p):
        return all((p['Cm']/p['g'] if key == 'branch_time' else p['Cm'] if key == 'sensor_capacity' else p['g']) == value for key, value in facts.items())
    if base['status'] == 'TWO_CANDIDATES':
        chosen = [p for p in base['candidates'] if fits(p)]
        return solution('UNIQUE_GIVEN_SENSOR_FACTS' if len(chosen) == 1 else 'TWO_CANDIDATES' if len(chosen) == 2 else 'INCOMPATIBLE_SENSOR_FACTS', candidates=chosen)
    if base['status'] == 'CONTINUUM':
        inv = base['continuum']; t, S = inv['time'], inv['endpoint_capacity_sum']
        if 'branch_time' in facts and facts['branch_time'] != t: return solution('INCOMPATIBLE_SENSOR_FACTS')
        cm = facts.get('sensor_capacity', facts.get('sensor_coupling', Q(0))*t)
        if cm == 0: return solution('CONTINUUM', continuum=inv)
        if not 0 < cm < S: return solution('INCOMPATIBLE_SENSOR_FACTS')
        p = member(inv, S-cm)
        return solution('UNIQUE_GIVEN_SENSOR_FACTS', candidates=[p]) if fits(p) else solution('INCOMPATIBLE_SENSOR_FACTS')
    return solution('NOT_EVALUATED_BASE_'+base['status'])


def core_dc(base, h):
    if base['status'] == 'TWO_CANDIDATES':
        values = [1/h+1/p['k'] for p in base['candidates']]
        return {'status': 'FINITE_CANDIDATES', 'values_K_W': values, 'different_core_DC': len(set(values)) > 1}
    if base['status'] == 'CONTINUUM':
        c = base['continuum']
        return {'status': 'OPEN_UNBOUNDED_RANGE', 'lower_open_K_W': 1/h+c['time']/c['endpoint_capacity_sum'], 'upper': 'unbounded'}
    return {'status': 'NOT_EVALUATED'}


def design(inputs):
    total, h = Q(inputs['source_total_core_surface_capacity_J_K']), Q(inputs['source_base_cooling_W_K'])
    for f in map(Q, inputs['core_fractions']):
        for k in map(Q, inputs['core_surface_conductance_W_K']):
            for cm_ratio in map(Q, inputs['sensor_to_core_capacity_ratios']):
                for time_ratio in map(Q, inputs['sensor_to_core_branch_time_ratios']):
                    Cc, Cs = total*f, total*(1-f); Cm = Cc*cm_ratio; g = Cm/(time_ratio*Cc/k)
                    p = {'Cc': Cc, 'Cs': Cs, 'Cm': Cm, 'k': k, 'g': g}
                    sid = 'f'+str(f)+'-k'+str(k)+'-m'+str(cm_ratio)+'-r'+str(time_ratio)
                    for ratio in map(Q, inputs['second_cooling_ratios']):
                        yield {'case_id': sid+'-h'+str(ratio), 'system_id': sid,
                            'design': {'core_fraction': f, 'sensor_capacity_ratio': cm_ratio, 'sensor_time_ratio': time_ratio, 'second_cooling_ratio': ratio},
                            'source_parameters': p, 'cooling_W_K': [h, h*ratio]}
