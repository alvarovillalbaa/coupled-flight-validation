"""Exact two-condition inverse without a prescribed capacity split."""
from fractions import Fraction as Q
import poly


def transfer(core, surface, g, tau, h):
    core, surface, g, tau, h = map(Q, (core, surface, g, tau, h))
    if min(core, surface, g, tau, h) <= 0:
        raise ValueError('positive capacities,conductance,sensor time and cooling')
    A = core*surface/g; B = core+surface+h*core/g
    return [h, B+tau*h, A+tau*B, tau*A]


def recover(h1, p1, h2, p2):
    h1, h2 = Q(h1), Q(h2); p1, p2 = list(map(Q, p1)), list(map(Q, p2))
    if len(p1) != 4 or len(p2) != 4 or min(h1, h2, *p1, *p2) <= 0:
        raise ValueError('two positive cubic unit-numerator transfer denominators')
    def refusal(reason):
        return {'status': 'PAIR_OUTSIDE_MODEL', 'reason': reason, 'parameters': None, 'certificate': None}
    if p1[0] != h1 or p2[0] != h2:
        return refusal('DC_NORMALIZATION_MISMATCH')
    if h1 == h2:
        if p1 != p2:
            return refusal('SAME_COOLING_DIFFERENT_TRANSFER')
        return {'status': 'INSUFFICIENT_DISTINCT_COOLING', 'reason': 'ONE_CONDITION_REPEATED', 'parameters': None, 'certificate': None}
    if p1[3] != p2[3]:
        return refusal('SHARED_CUBIC_COEFFICIENT_MISMATCH')
    delta = [(b-a)/(h2-h1) for a, b in zip(p1, p2)]
    residual = [a-h1*b for a, b in zip(p1, delta)]
    if residual[0] != 0:
        return refusal('INTERVENTION_CONSTANT_IDENTITY')
    q = poly.trim(delta); r = poly.trim(residual[1:]); common = poly.gcd(q, r)
    if len(common) != 2 or common[0] == 0:
        return refusal('NO_UNIQUE_FIRST_ORDER_COMMON_FACTOR')
    factor = [v/common[0] for v in common]; tau = factor[1]
    if len(q) != 3 or len(r) != 3 or tau <= 0:
        return refusal('POSITIVE_CUBIC_TOPOLOGY_MISMATCH')
    total = r[0]; k = q[1]-tau; A = p1[3]/tau
    if min(total, k, A) <= 0:
        return refusal('NONPOSITIVE_INTERMEDIATE_PARAMETER')
    surface = A/k; core = total-surface; g = core/k
    if min(core, surface, g) <= 0:
        return refusal('NONPOSITIVE_THERMAL_PARAMETER')
    if transfer(core, surface, g, tau, h1) != p1 or transfer(core, surface, g, tau, h2) != p2:
        return refusal('COMPLETE_TRANSFER_RECONSTRUCTION_MISMATCH')
    qfactor, qrem = poly.divide(q, factor); rfactor, rrem = poly.divide(r, factor)
    B = r[1]-total*q[1]
    if qrem or rrem or B != -core*core/g or B >= 0:
        return refusal('NONDEGENERACY_CERTIFICATE_MISMATCH')
    parameters = {'core_capacity_J_K_exact': str(core), 'surface_capacity_J_K_exact': str(surface),
                  'conductance_W_K_exact': str(g), 'sensor_tau_s_exact': str(tau), 'core_fraction_exact': str(core/total)}
    certificate = {'difference_Q_coefficients_exact': list(map(str, q)), 'zero_cooling_R_coefficients_exact': list(map(str, r)),
                   'common_factor_coefficients_exact': list(map(str, factor)), 'Q_quotient_exact': list(map(str, qfactor)),
                   'R_quotient_exact': list(map(str, rfactor)), 'Q_remainder_exact': [], 'R_remainder_exact': [],
                   'negative_nondegeneracy_B_exact': str(B), 'negative_core_squared_over_g_exact': str(-core*core/g),
                   'cooling_difference_amplification_exact': str((h1+h2)/abs(h2-h1)),
                   'tau_numerator_cancellation_indicator_exact': str((p1[3]+abs(total*q[2]))/abs(p1[3]-total*q[2])),
                   'tau_denominator_cancellation_indicator_exact': str((abs(r[1])+abs(total*q[1]))/abs(B))}
    return {'status': 'EXACT_MODEL_UNIQUE', 'reason': None, 'parameters': parameters, 'certificate': certificate}
