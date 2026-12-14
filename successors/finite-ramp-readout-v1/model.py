"""Finite normalized network trajectories with a whole-step analytic tail."""
from fractions import Fraction as Q
import numeric as n

TICKS = [1, 2, 4, 8, 16]
DEGREE = 32


def clock(candidates, h0, h1):
    h0, h1 = Q(h0), Q(h1)
    if min(h0, h1) <= 0 or not candidates:
        raise ValueError('positive cooling/candidates')
    rates = []
    for p in candidates:
        Cc, Cs, Cm, k, g = [p[key] for key in ['Cc', 'Cs', 'Cm', 'k', 'g']]
        if min(Cc, Cs, Cm, k, g) <= 0:
            raise ValueError('positive network')
        rates += [(2 * k + h0) / Cc, (2 * (k + g) + max(h0, h1)) / Cs, 2 * g / Cm]
    return 1 / max(rates)


def trajectory(p, h0, h1, tau, rise):
    Cc, Cs, Cm, k, g = [p[key] for key in ['Cc', 'Cs', 'Cm', 'k', 'g']]
    h0, h1, tau, rise = map(Q, [h0, h1, tau, rise])
    if rise not in [Q(1, 4), Q(1), Q(2)] or min(h0, h1, tau) <= 0:
        raise ValueError('registered ramp/domain')
    assert tau * max((2 * k + h0) / Cc, (2 * (k + g) + max(h0, h1)) / Cs, 2 * g / Cm) <= 1
    x = [n.point(1 + h0 / k), n.point(1), n.point(1)]
    a, b, d, e, forcing = map(n.point, [tau * k / Cc, tau * k / Cs, tau * g / Cs, tau * g / Cm, tau * h0 / Cc])
    delta = n.point(Q(1, 8))
    inverses = [None] + [n.point(Q(1, j)) for j in range(1, DEGREE + 1)]
    tail_factor = n.point(Q(24, 8**33))[1]
    outputs = []
    energy_checks = 0
    for step in range(16):
        t = Q(step, 8)
        beta = (h1 - h0) / rise if t < rise else Q(0)
        h = h0 + (h1 - h0) * t / rise if t < rise else h1
        assert abs(tau * beta / Cs) <= 4
        # Exact affine-generator conservation: internal exchanges cancel.
        assert -Cc * tau * k / Cc + Cs * tau * k / Cs == 0
        assert Cc * tau * k / Cc - Cs * tau * (k + g + h) / Cs + Cm * tau * g / Cm == -tau * h
        assert Cs * tau * g / Cs - Cm * tau * g / Cm == 0
        assert Cc * tau * h0 / Cc == tau * h0
        assert Cs * (-tau * beta / Cs) == -tau * beta
        energy_checks += 5
        c, slope = n.point(tau * (k + g + h) / Cs), n.point(-tau * beta / Cs)
        coefficients = [x]
        before = [n.ZERO] * 3
        current = x
        for order in range(DEGREE):
            core = n.mul(a, n.sub(current[1], current[0]))
            if order == 0:
                core = n.add(core, forcing)
            surface = n.add(n.sub(n.mul(b, current[0]), n.mul(c, current[1])), n.mul(d, current[2]))
            surface = n.add(surface, n.mul(slope, before[1]))
            sensor = n.mul(e, n.sub(current[1], current[2]))
            following = [n.mul(v, inverses[order + 1]) for v in [core, surface, sensor]]
            coefficients.append(following)
            before, current = current, following
        M = max([n.HI.create_decimal(1)] + [max(v[0].copy_abs(), v[1].copy_abs()) for v in x])
        tail = n.HI.multiply(M, tail_factor)
        next_x = []
        for j in range(3):
            value = coefficients[-1][j]
            for row in reversed(coefficients[:-1]):
                value = n.add(n.mul(value, delta), row[j])
            next_x.append(n.inflate(value, tail))
        x = next_x
        if step + 1 in TICKS:
            outputs.append(x[2])
    return outputs, energy_checks


def difference(candidates, h0, h1, tau, rise, heat):
    if len(candidates) != 2 or Q(heat) <= 0:
        raise ValueError('positive-heat twin pair')
    a, ac = trajectory(candidates[0], h0, h1, tau, rise)
    b, bc = trajectory(candidates[1], h0, h1, tau, rise)
    factor = n.point(Q(heat) / h0)
    result = [n.quantize(n.mul(factor, n.sub(x, y))) for x, y in zip(a, b, strict=True)]
    if any(hi - lo > Q(1, 10**12) for lo, hi in result):
        raise ValueError('sample-difference width gate')
    return result, ac + bc


def gap(differences):
    absolute = [[Q(0) if lo <= 0 <= hi else min(abs(lo), abs(hi)), max(abs(lo), abs(hi))] for lo, hi in differences]
    return [max(v[0] for v in absolute), max(v[1] for v in absolute)]


def noise(gap_interval, allowances):
    if gap_interval is None:
        return ['NO_PAIR'] * len(allowances)
    lo, hi = gap_interval
    return ['DISJOINT' if lo > 2 * Q(e) else 'OVERLAP' if hi <= 2 * Q(e) else 'UNRESOLVED_ARITHMETIC' for e in allowances]
