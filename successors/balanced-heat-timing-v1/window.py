"""Directed certificates for the optimal balanced terminal read."""

from fractions import Fraction as Q


def magnitude(capacity, conductance, lag):
    at_zero = conductance / capacity**2
    return min(at_zero, 1 / (capacity * lag)) if lag else at_zero


def orient(lower, upper, sign):
    return (lower, upper) if sign > 0 else (-upper, -lower)


def certify(time, at, model, maximum, target, guess, plan):
    half = Q(time, 2)
    q_tail, _ = at(time)
    _, impulse_half = at(half)
    sign = 1 if impulse_half[0] > 0 else -1 if impulse_half[1] < 0 else 0

    def gain(cut, direction):
        a, _ = at(cut)
        b, _ = at(cut + half)
        return orient(2*(b[0] - a[1]) - q_tail[1], 2*(b[1] - a[0]) - q_tail[0], direction)

    def slopes(cut):
        _, a = at(cut)
        _, b = at(cut + half)
        return orient(b[0] - a[1], b[1] - a[0], sign)

    def window(left, right, kind):
        candidates = [(gain(cut, sign), cut) for cut in (left, right)]
        (lower, _), cut = max(candidates)
        capacity, conductance = model[2], model[4]
        curvature = 2 * (magnitude(capacity, conductance, left)
                         + magnitude(capacity, conductance, left + half))
        upper = max(bounds[1] for bounds, _ in candidates) + curvature * (right-left)**2 / 8
        return [kind, sign, left, right, cut, lower, upper]

    if not sign:
        witness = max((gain(Q(0), direction)[0], direction) for direction in (-1, 1))
        return ["unrestricted", witness[1], Q(0), Q(0), Q(0), witness[0], 2*maximum - q_tail[0]]

    if slopes(half)[0] >= 0:
        return window(half, half, "edge")

    grid = 1 << plan["window_grid_bits"]
    interval = None
    for radius in plan["window_radii_grid_units"]:
        left, right = max(Q(0), Q(guess-radius, grid)), min(half, Q(guess+radius, grid))
        if slopes(left)[0] >= 0 and slopes(right)[1] <= 0:
            candidate = window(left, right, "interior")
            if candidate[-1] <= target or candidate[-2] > target:
                return candidate
            interval = left, right
    left, right = interval if interval else (Q(0), half)
    if slopes(right)[1] > 0:
        # The optimum could be the edge or anywhere after a strictly rising cut.
        # A nonnegative slope at the edge was handled above.
        for shift in range(plan["fallback_window_steps"], 0, -1):
            before_edge = half * (1 - Q(1, 1 << shift))
            if slopes(before_edge)[0] >= 0:
                return window(before_edge, half, "edge_bracket")
        return ["unrestricted", sign, Q(0), Q(0), Q(0), gain(Q(0), sign)[0], 2*maximum - q_tail[0]]

    for _ in range(plan["fallback_window_steps"]):
        candidate = window(left, right, "interior")
        if candidate[-1] <= target or candidate[-2] > target:
            return candidate
        mid = (left + right) / 2
        lo, hi = slopes(mid)
        if lo >= 0:
            left = mid
        elif hi <= 0:
            right = mid
        else:
            return candidate
    return window(left, right, "interior")


def bracket(target, lo, hi, propose, certify_at):
    """Search approximate and certified times while preserving indeterminate cases."""
    first, last = lo, hi
    while last - first > 1:
        mid = (first + last) // 2
        if propose(mid)[1] > target:
            last = mid
        else:
            first = mid

    uncertain = []
    lower = upper = None
    seen = set()

    def inspect(time):
        nonlocal lo, hi, lower, upper
        if time in seen or time < lo or time > hi:
            return
        seen.add(time)
        certificate = certify_at(time)
        if certificate[-1] <= target:
            lo, lower = time, certificate
        elif certificate[-2] > target:
            hi, upper = time, certificate
        else:
            uncertain.append(time)

    for time in (first, last, lo, hi):
        inspect(time)
        if lower and upper and hi-lo == 1:
            break
    while hi - lo > 1:
        midpoint = (lo + hi) // 2
        options = (midpoint, midpoint-1, midpoint+1)
        time = next((x for x in options if lo < x < hi and x not in seen), None)
        if time is None:
            break
        inspect(time)
    return [lo, hi], lower, upper, sorted(uncertain)
