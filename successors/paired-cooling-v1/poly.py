"""Small exact-rational polynomial Euclidean certificates, ascending powers."""
from fractions import Fraction as Q


def trim(values):
    out = list(map(Q, values))
    while out and out[-1] == 0:
        out.pop()
    return out


def divide(a, b):
    a, b = trim(a), trim(b)
    if not b:
        raise ValueError('nonzero divisor')
    quotient = [Q(0)]*max(0, len(a)-len(b)+1)
    while a and len(a) >= len(b):
        shift = len(a)-len(b); factor = a[-1]/b[-1]; quotient[shift] = factor
        for j, value in enumerate(b):
            a[shift+j] -= factor*value
        a = trim(a)
    return trim(quotient), a


def gcd(a, b):
    a, b = trim(a), trim(b); steps = 0
    while b:
        _, remainder = divide(a, b); a, b = b, remainder; steps += 1
        if steps > 8:
            raise ValueError('degree-bounded Euclidean budget')
    return [x/a[-1] for x in a] if a else []
