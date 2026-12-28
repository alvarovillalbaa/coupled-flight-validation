"""Fast floating-point proposals for directed certification."""

from math import exp, expm1, fsum, hypot


def spectrum(model):
    cc, cs, cm, k, g, h = map(float, model)
    x, y, z = k / cc, (k + g + h) / cs, g / cm
    u, v = (k / cc) * (k / cs), (g / cs) * (g / cm)
    center, radius = (x + y) / 2, hypot(x - y, 2 * u**0.5) / 2

    def minor(rate):
        return (rate - x) * (rate - y) - u

    limits = (0, center - radius, center + radius, x + y + z)
    rates = []
    for index, (lo, hi) in enumerate(zip(limits[:-1], limits[1:], strict=True)):
        for _ in range(55):
            mid = (lo + hi) / 2
            value = (mid - z) * minor(mid) - v * (mid - x)
            if (value > 0) == (index % 2 == 0):
                hi = mid
            else:
                lo = mid
        rates.append((lo + hi) / 2)
    return tuple((rate, minor(rate) / ((rate - rates[j-1]) * (rate - rates[j-2])) / cm)
                 for j, rate in enumerate(rates))


def searcher(model, alternative, grid):
    terms = spectrum(model) + tuple((rate, -coefficient) for rate, coefficient in spectrum(alternative))

    def impulse(t):
        return fsum(c * exp(-r*t) for r, c in terms)

    def step(t):
        return fsum(-c * expm1(-r*t) / r for r, c in terms)

    def propose(time):
        half = time / 2
        sign = 1 if impulse(half) > 0 else -1
        lo, hi = 0, int(grid * half)
        while hi - lo > 1:
            mid = (lo + hi) // 2
            a = mid / grid
            if sign * (impulse(a + half) - impulse(a)) > 0:
                lo = mid
            else:
                hi = mid
        a = hi / grid
        gain = sign * (2 * (step(a + half) - step(a)) - step(time))
        return hi, gain

    return propose
