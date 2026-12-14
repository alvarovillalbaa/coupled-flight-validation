"""Prescribed-heat subsystem, exact parameter map and primary RK4 solver."""

from fractions import Fraction as Q
import math

ALPHA = Q(3, 5)
CORE_SHARE = float(ALPHA)
SURFACE_SHARE = float(1 - ALPHA)


def card(capacity, conductance, cooling):
    values = tuple(Q(x) for x in (capacity, conductance, cooling))
    if not all(x > 0 for x in values):
        raise ValueError("positive C/k/h required")
    return values


def paired(parameters):
    c, k, h = parameters
    other_c = ALPHA * c * h / k
    return card(other_c, k * (other_c / c) ** 2, h)


def transfer(parameters):
    c, k, h = parameters
    return ALPHA * (1 - ALPHA) * c * c / k, c + ALPHA * c * h / k, h


def recover_two_cooling(b1, b2, h1, h2):
    b1, b2, h1, h2 = map(Q, (b1, b2, h1, h2))
    if h1 == h2:
        raise ValueError("distinct independently known cooling required")
    c = (h2 * b1 - h1 * b2) / (h2 - h1)
    slope = (b2 - b1) / (h2 - h1)
    if c <= 0 or slope <= 0:
        raise ValueError("incompatible positive thermal parameters")
    return c, ALPHA * c / slope


def distinguish(first, second, epsilon, same_parameters=False):
    if same_parameters:
        return "SAME_PARAMETERS"
    lo1, hi1 = first * (1 - epsilon), first * (1 + epsilon)
    lo2, hi2 = second * (1 - epsilon), second * (1 + epsilon)
    return "DISJOINT" if hi1 < lo2 or hi2 < lo1 else "OVERLAP"


def sensitivity(parameters, alternate_h, epsilon):
    c, k, h = parameters
    other = paired(parameters)
    a, b, _ = transfer(parameters)
    b2 = transfer((c, k, alternate_h))[1]
    other_b2 = transfer((other[0], other[1], alternate_h))[1]
    low = (b * (1 - epsilon)) ** 2 - 4 * h * a * (1 + epsilon) / (1 - ALPHA)
    high = (b * (1 + epsilon)) ** 2 - 4 * h * a * (1 - epsilon) / (1 - ALPHA)
    support = ("ALL_TWO_POSITIVE" if low > 0 else "TANGENT_SINGLE" if low == high == 0
               else "INCLUDES_TANGENCY" if low == 0 else "MIXED_REAL_ROOT_SUPPORT")
    radius = epsilon * (alternate_h * b + h * b2) / abs(alternate_h - h)
    return {"epsilon": str(epsilon), "discriminant_bounds": [str(low), str(high)],
            "surface_coefficient_box": support,
            "core_slope": distinguish(100 / (ALPHA * c), 100 / (ALPHA * other[0]), epsilon, c == other[0]),
            "second_cooling_B": distinguish(b2, other_b2, epsilon, c == other[0]),
            "two_h_capacity_interval_J_K": [str(c - radius), str(c + radius)],
            "capacity_interval_strictly_positive": c - radius > 0}


def rhs(state, heat, parameters):
    c, k, h = map(float, parameters)
    core, surface, _ = state
    exchange = k * (core - surface)
    rejected = h * surface
    return [(heat - exchange) / (CORE_SHARE * c),
            (exchange - rejected) / (SURFACE_SHARE * c), rejected]


def segments(profile):
    if profile == 'step':
        return [(0, 60, 100, 0), (60, 120, 100, 0)]
    if profile == 'pulse':
        return [(0, 60, 300, 0), (60, 120, 0, 0)]
    if profile == 'ramp':
        return [(0, 60, 0, Q(10, 3)), (60, 120, 200, 0)]
    raise ValueError("unknown prescribed heat profile")


def trajectory(parameters, profile, step):
    if step not in (.5, .25, .125):
        raise ValueError("registered dyadic step required")
    state = [0., 0., 0.]
    float_parameters = tuple(map(float, parameters))
    trace = [[0., *state]]
    total_heat = Q(0)
    for begin, end, initial, slope in segments(profile):
        duration = end - begin
        total_heat += Q(initial) * duration + Q(slope) * duration ** 2 / 2
        heat_initial, heat_slope = float(initial), float(slope)
        for i in range(round(duration / step)):
            local = i * step
            def derivative(y, at):
                return rhs(y, heat_initial + heat_slope * at, float_parameters)
            first = derivative(state, local)
            second = derivative([y + step * dy / 2 for y, dy in zip(state, first)], local + step / 2)
            third = derivative([y + step * dy / 2 for y, dy in zip(state, second)], local + step / 2)
            fourth = derivative([y + step * dy for y, dy in zip(state, third)], local + step)
            state = [y + step * (a + 2 * b + 2 * c + d) / 6
                     for y, a, b, c, d in zip(state, first, second, third, fourth)]
            time = begin + (i + 1) * step
            if time % 10 == 0:
                trace.append([time, *state])
    c = float(parameters[0])
    stored = c * (CORE_SHARE * state[0] + SURFACE_SHARE * state[1])
    residual = abs(float(total_heat) - stored - state[2]) / max(1, float(total_heat))
    assert len(trace) == 13 and all(math.isfinite(x) for row in trace for x in row)
    return {"trace": trace, "input_J": float(total_heat), "stored_J": stored,
            "rejected_J": state[2], "balance_relative": residual}
