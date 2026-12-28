"""Exact common-scale necessary noise barrier and literal common centers."""
from fractions import Fraction as Q
import record


def admitted(parameters, readings):
    assert set(parameters) == set(record.NAMES)
    theta = {k: Q(v) for k, v in parameters.items()}
    assert all(v > 0 for v in theta.values())
    y = [tuple(map(Q, pair)) for pair in readings]
    assert len(y) == 7 and all(len(pair) == 2 and 0 <= pair[0] <= pair[1] for pair in y)
    assert y[0] == (0, 0) and max(a for a, _ in y) > 0
    return theta, y


def dynamics(theta, q):
    Cc, Cs, Cm, k, g, h = (Q(theta[n]) for n in record.NAMES)
    assert min(Cc, Cs, Cm, k, g, h, q) > 0
    return [[-k/Cc, k/Cc, Q(0)], [k/Cs, -(k+g+h)/Cs, g/Cs], [Q(0), g/Cm, -g/Cm]], [Q(0), Q(0), q/Cm]


def witness(theta, y, scale, epsilon, target):
    scale, epsilon, target = map(Q, [scale, epsilon, target])
    assert scale > 1+target and target > 0 and epsilon > 0
    centers = [(hi+lo/scale)/2 for lo, hi in y]
    radii = [(hi-lo/scale)/2 for lo, hi in y]
    assert max(radii) <= epsilon
    return {'status': 'REFUTED_UNIFORM_PARAMETER_BOX', 'scale': scale, 'epsilon_K': epsilon,
            'alternative_parameters': {k: scale*v for k, v in theta.items()}, 'centers_K': centers,
            'cover_radii_K': radii, 'maximum_residual_bound_K': max(radii), 'minimum_relative_diameter': scale-1}


def budget(theta, y, epsilon, target):
    epsilon, target = Q(epsilon), Q(target)
    assert epsilon >= 0 and target > 0
    bounds = [lo/(hi-2*epsilon) for lo, hi in y if hi > 2*epsilon]
    cap = min(bounds) if bounds else None
    if cap is not None and cap <= 1+target:
        return {'status': 'NOT_REFUTED_BY_COMMON_SCALE', 'epsilon_K': epsilon, 'interval_scale_cap': cap}
    scale = min(Q(51, 50), (1+target+cap)/2) if cap is not None else Q(51, 50)
    return {**witness(theta, y, scale, epsilon, target), 'interval_scale_cap': cap}


def card(original, old_noise, p):
    theta, y = admitted(original['parameters'], original['observations_K'])
    target = Q(p['relative_diameter'])
    factor = target/(2*(1+target))
    barrier = [factor*max(v[i] for v in y) for i in [0, 1]]
    sufficient = Q(old_noise['radius']['epsilon_K'])
    assert 0 < sufficient < barrier[0] <= barrier[1]
    scale = Q(p['probe_scale'])
    probe_epsilon = max((hi-lo/scale)/2 for lo, hi in y)
    result = {'parameter_index': original['parameter_index'], 'source_observations_sha256': record.digest(original['observations_K']),
              'source_parameters_sha256': record.digest(original['parameters']), 'necessary_barrier_interval_K': barrier,
              'old_sufficient_radius_K': sufficient, 'old_positive_error_refusals_preserved': True,
              'fixed': [budget(theta, y, e, target) for e in p['fixed_comparison_budgets_K']],
              'probe': witness(theta, y, scale, probe_epsilon, target)}
    A, b = dynamics(theta, Q(p['step_W']))
    alt = result['probe']['alternative_parameters']
    A2, b2 = dynamics(alt, Q(p['step_W']))
    assert A == A2 and b == [scale*v for v in b2]
    return result
