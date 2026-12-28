"""Scalar analytic response and rational inverse audit, without primary imports."""

from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ALPHA = Q(3, 5)


def dec(value):
    value = Q(value)
    return D(value.numerator) / D(value.denominator)


def coefficients(parameters):
    c, k, h = map(Q, parameters)
    cc, cs = ALPHA * c, (1 - ALPHA) * c
    return cc * cs / k, cc + cs + cc * h / k, h


def analytic(parameters, profile):
    c, k, h = map(dec, parameters)
    cc, cs = dec(ALPHA) * c, dec(1 - ALPHA) * c
    a, b = cc * cs / k, c + cc * h / k
    root = (b * b - 4 * a * h).sqrt()
    slow, fast = -2 * h / (b + root), -(b + root) / (2 * a)
    if profile == 'step': segments = [(0, 60, Q(100), Q(0)), (60, 120, Q(100), Q(0))]
    elif profile == 'pulse': segments = [(0, 60, Q(300), Q(0)), (60, 120, Q(0), Q(0))]
    elif profile == 'ramp': segments = [(0, 60, Q(0), Q(10, 3)), (60, 120, Q(200), Q(0))]
    else: raise ValueError('unknown heat profile')
    surface = velocity = rejected = D(0)
    trace = [[D(0), D(0), D(0), D(0)]]
    for begin, end, initial, slope in segments:
        heat, rate = dec(initial), dec(slope)
        constant = heat / h - b * rate / (h * h)
        linear = rate / h
        delta, derivative = surface - constant, velocity - linear
        first = (derivative - fast * delta) / (slow - fast)
        second = (slow * delta - derivative) / (slow - fast)
        for at in range(10, end - begin + 1, 10):
            t = D(at); es, ef = (slow * t).exp(), (fast * t).exp()
            next_surface = constant + linear * t + first * es + second * ef
            next_velocity = linear + first * slow * es + second * fast * ef
            integral = constant * t + linear * t * t / 2 + first * (es - 1) / slow + second * (ef - 1) / fast
            core = (1 + h / k) * next_surface + (cs / k) * next_velocity
            trace.append([D(begin + at), core, next_surface, rejected + h * integral])
        surface, velocity = next_surface, next_velocity
        rejected += h * integral
    return trace


def budget_reference(parameters, alternate_h, epsilon):
    c, k, h = parameters
    a, b, _ = coefficients(parameters)
    partner_c = h * a / ((1 - ALPHA) * c)
    partner_k = ALPHA * (1 - ALPHA) * partner_c ** 2 / a
    b2 = coefficients((c, k, alternate_h))[1]
    alternate_b2 = coefficients((partner_c, partner_k, alternate_h))[1]
    discriminants = [(b * (1 - epsilon)) ** 2 - 4 * h * a * (1 + epsilon) / (1 - ALPHA),
                     (b * (1 + epsilon)) ** 2 - 4 * h * a * (1 - epsilon) / (1 - ALPHA)]
    support = ('ALL_TWO_POSITIVE' if discriminants[0] > 0 else 'TANGENT_SINGLE' if discriminants == [0, 0]
               else 'INCLUDES_TANGENCY' if discriminants[0] == 0 else 'MIXED_REAL_ROOT_SUPPORT')
    def separate(first, second):
        if c == partner_c: return 'SAME_PARAMETERS'
        gap = abs(first - second) - epsilon * (first + second)
        return 'DISJOINT' if gap > 0 else 'OVERLAP'
    radius = epsilon * (alternate_h * b + h * b2) / abs(alternate_h - h)
    return {'epsilon': str(epsilon), 'discriminant_bounds': list(map(str, discriminants)),
            'surface_coefficient_box': support,
            'core_slope': separate(100 / (ALPHA * c), 100 / (ALPHA * partner_c)),
            'second_cooling_B': separate(b2, alternate_b2),
            'two_h_capacity_interval_J_K': [str(c - radius), str(c + radius)],
            'capacity_interval_strictly_positive': c - radius > 0}


def native_rhs_probes(rows):
    sys.path.insert(0, str(ROOT / 'src'))
    from coupled_flight.model import rhs
    native = json.loads((ROOT / 'model_cards/electric-vertical-v1.json').read_text())['parameters']
    comparisons, maximum = 0, 0.
    for row in rows:
        for name in ('parameters_C_k_h', 'partner_C_k_h'):
            c, k, _ = map(Q, row[name])
            card = dict(native, heat_capacity_J_K=float(c), core_surface_W_K=float(k))
            for cr, sr, speed in [(0, 0, 0), (10, 3, 0), (2, 8, 3), (20, 5, 3)]:
                state = [0., float(speed), .9, 295. + cr, 295. + sr] + [0.] * 7
                actual = rhs(state, 1., {'ambient_K': 295., 'resistance_scale': 1., 'derate': 1., 'gust': 0.}, card, 'two_node')
                heat = Q(actual[7] + card['motor_heat_fraction'] * actual[9])
                h = Q(5) * (1 + Q(1, 25) * speed)
                transfer = k * (cr - sr)
                expected = [(heat - transfer) / (ALPHA * c), (transfer - h * sr) / ((1 - ALPHA) * c)]
                for value, target in zip(actual[3:5], expected, strict=True):
                    error = abs(value - float(target)); maximum = max(maximum, error)
                    assert error <= 1e-12; comparisons += 1
    return comparisons, maximum


def audit():
    started = time.monotonic()
    raw = (HERE / 'results/study.json').read_bytes(); study = json.loads(raw)
    protocol = json.loads((HERE / 'protocol.json').read_text())
    expected = {(Q(1800), ALPHA * Q(h) * Q(r), Q(h)) for h in protocol['parameters']['convection_W_K']
                for r in protocol['parameters']['normalized_conductance_ratios']}
    expected.update((Q(1800), Q(k), Q(28, 5)) for k in ('6', '12', '24'))
    assert {tuple(map(Q, row['parameters_C_k_h'])) for row in study['rows']} == expected
    exact_checks = decimal_comparisons = solves = 0
    maximum_fine_K = maximum_all_K = maximum_rejected = maximum_stored = D(0)
    core_counts, cooling_counts, box_counts = Counter(), Counter(), Counter()
    def require(condition, label):
        nonlocal exact_checks
        exact_checks += 1
        if not condition: raise AssertionError(label)
    with localcontext() as context:
        context.prec = 80
        for row in study['rows']:
            c, k, h = p = tuple(map(Q, row['parameters_C_k_h']))
            partner = tuple(map(Q, row['partner_C_k_h']))
            a, b, _ = coefficients(p)
            other_c = h * a / ((1 - ALPHA) * c)
            other_k = ALPHA * (1 - ALPHA) * other_c * other_c / a
            require(partner == (other_c, other_k, h), 'Vieta pair')
            require(coefficients(partner) == (a, b, h), 'surface polynomial identity')
            require(tuple(map(Q, row['surface_A_B_h'])) == (a, b, h), 'reported transfer')
            require(b == c + other_c and h * a / (1 - ALPHA) == c * other_c, 'quadratic roots')
            require(row['distinct_parameters'] == (c != other_c), 'fold classification')
            h2 = Q(row['alternate_h']); b2 = coefficients((c, k, h2))[1]
            require(h != h2, 'two known cooling holds')
            inferred_c = b - h * (b2 - b) / (h2 - h)
            inferred_k = ALPHA * inferred_c * (h2 - h) / (b2 - b)
            require((inferred_c, inferred_k) == (c, k), 'two-h unique inversion')
            require((coefficients((other_c, other_k, h2))[1] == b2) == (c == other_c), 'no remapping at second h')
            require(row['capacity_B_relative_condition'] == (None if c == other_c else str((c + other_c) / abs(c - other_c))), 'condition')
            require(row['relative_slope_separation_threshold'] == str(abs(c - other_c) / (c + other_c)), 'slope threshold')
            for budget in row['sensitivity']:
                require(budget == budget_reference(p, h2, Q(budget['epsilon'])), 'exact error rectangles')
                core_counts[budget['core_slope']] += 1; cooling_counts[budget['second_cooling_B']] += 1
                box_counts[budget['surface_coefficient_box']] += 1
            require([r['profile'] for r in row['probes']] == ['step', 'pulse', 'ramp'], 'complete probes')
            for probe in row['probes']:
                require([Q(q['h']) for q in probe['conditions']] == [h, h2], 'cooling conditions')
                for condition in probe['conditions']:
                    cooling = Q(condition['h'])
                    exact = [analytic((q[0], q[1], cooling), probe['profile']) for q in (p, partner)]
                    if cooling == h:
                        require(max(abs(x[2] - y[2]) for x, y in zip(exact[0], exact[1], strict=True)) < D('1e-60'), 'analytic surface pair')
                    require([r['step_s'] for r in condition['runs']] == [.5, .25, .125], 'complete steps')
                    for run in condition['runs']:
                        require(len(run['members']) == 2, 'both members')
                        for member, reference, parameters in zip(run['members'], exact, (p, partner), strict=True):
                            solves += 1
                            require([r[0] for r in member['trace']] == list(range(0, 121, 10)), 'sample grid')
                            for point, target in zip(member['trace'], reference, strict=True):
                                for i in (1, 2):
                                    difference = abs(dec(Q(point[i])) - target[i]); decimal_comparisons += 1
                                    maximum_all_K = max(maximum_all_K, difference)
                                    if run['step_s'] == .125:
                                        maximum_fine_K = max(maximum_fine_K, difference)
                                        assert difference <= D('1e-7')
                                difference = abs(dec(Q(point[3])) - target[3]) / max(D(1), dec(member['input_J']))
                                decimal_comparisons += 1
                                if run['step_s'] == .125:
                                    maximum_rejected = max(maximum_rejected, difference)
                                    assert difference <= D('1e-10')
                            stored = dec(parameters[0]) * (dec(ALPHA) * reference[-1][1] + dec(1 - ALPHA) * reference[-1][2])
                            assert abs(stored + reference[-1][3] - dec(member['input_J'])) < D('1e-60')
                            decimal_comparisons += 1
                            if run['step_s'] == .125:
                                difference = abs(dec(member['stored_J']) - stored) / max(D(1), dec(member['input_J']))
                                maximum_stored = max(maximum_stored, difference)
                                assert difference <= D('1e-10')
                                decimal_comparisons += 1
                            require(member['balance_relative'] <= 1e-11, 'primary heat balance')
                if time.monotonic() - started > 120: raise TimeoutError('independent phase 120 s budget')
    require(solves == 684, 'all trajectory solves')
    require(dict(core_counts) == study['summary']['core_slope_budget_counts'], 'core budget counts')
    require(dict(cooling_counts) == study['summary']['second_h_B_budget_counts'], 'cooling budget counts')
    require(dict(box_counts) == study['summary']['surface_coefficient_box_counts'], 'box counts')
    native_count, native_error = native_rhs_probes(study['rows'])
    return {'status': 'PASS', 'study_sha256': hashlib.sha256(raw).hexdigest(), 'parameter_cards': 19,
            'trajectory_solves_checked': solves, 'Decimal80_sample_comparisons': decimal_comparisons,
            'exact_rational_grouped_checks': exact_checks, 'native_thermal_RHS_comparisons': native_count,
            'maximum_native_RHS_absolute_K_s': native_error,
            'maximum_fine_sample_absolute_K': str(maximum_fine_K),
            'maximum_all_step_sample_absolute_K': str(maximum_all_K),
            'maximum_fine_rejected_energy_relative': str(maximum_rejected),
            'maximum_fine_stored_energy_relative': str(maximum_stored),
            'primary_modules_imported': False, 'shared_written_topology': True,
            'physical_validation': False, 'full_coupled_equivalence_claimed': False}
