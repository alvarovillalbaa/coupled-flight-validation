"""Directed Decimal60 operations; no transcendental operation is needed."""
from decimal import Context, Decimal as D, ROUND_FLOOR, ROUND_CEILING
from fractions import Fraction as Q
LO = Context(prec=60, rounding=ROUND_FLOOR)
HI = Context(prec=60, rounding=ROUND_CEILING)
ZERO = (D(0), D(0))


def point(q):
    q = Q(q)
    a, b = D(q.numerator), D(q.denominator)
    return LO.divide(a, b), HI.divide(a, b)


def add(a, b):
    return LO.add(a[0], b[0]), HI.add(a[1], b[1])


def sub(a, b):
    return LO.subtract(a[0], b[1]), HI.subtract(a[1], b[0])


def mul(a, b):
    return min(LO.multiply(x, y) for x in a for y in b), max(HI.multiply(x, y) for x in a for y in b)


def quantize(pair):
    scale = 2**60
    lo, hi = map(Q, pair)
    return [Q(lo.numerator * scale // lo.denominator, scale), Q(-((-hi.numerator * scale) // hi.denominator), scale)]


def inflate(pair, radius):
    return LO.subtract(pair[0], radius), HI.add(pair[1], radius)
