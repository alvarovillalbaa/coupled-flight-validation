"""Sensor step enclosures by fixed-point positive uniformization."""

from fractions import Fraction as Q
from functools import cache
from math import ceil, factorial


def product(left,right,divisor,increment):
    return [[(sum(left[i][k]*right[k][j] for k in range(3))+increment)//divisor
             for j in range(3)] for i in range(3)]


@cache
def rates(model):
    cc,cs,cm,k,g,h = model
    return [[-k/cc,k/cc,Q(0)],[k/cs,-(k+g+h)/cs,g/cs],[Q(0),g/cm,-g/cm]]


def propagate(model,t,bits,degree):
    A = rates(model)
    u = max(-A[i][i] for i in range(3))*t
    dt = Q(t)
    squarings = 0
    while u>Q(1,8):
        dt /= 2
        u /= 2
        squarings += 1
    grid = 1<<bits
    B = [[(dt*A[i][j]+u*(i==j))*grid for j in range(3)] for i in range(3)]
    lower_B = [[v.__floor__() for v in row] for row in B]
    upper_B = [[ceil(v) for v in row] for row in B]
    identity = [[grid*(i==j) for j in range(3)] for i in range(3)]
    lo = hi = identity
    low_sum = [row[:] for row in identity]
    high_sum = [row[:] for row in identity]
    scalar = argument = Q(1)
    for n in range(1,degree+1):
        lo = product(lo,lower_B,grid*n,0)
        hi = product(hi,upper_B,grid*n,grid*n-1)
        for i in range(3):
            for j in range(3):
                low_sum[i][j] += lo[i][j]
                high_sum[i][j] += hi[i][j]
        argument *= -u/n
        scalar += argument
    scalar_lo = scalar-argument*u/(degree+1)
    remainder = u**(degree+1)/factorial(degree+1)/(1-u/(degree+2))
    lo = [[(scalar_lo*v).__floor__() for v in row] for row in low_sum]
    hi = [[min(grid,ceil(scalar*v+grid*remainder)) for v in row] for row in high_sum]
    for _ in range(squarings):
        lo = product(lo,lo,grid,0)
        hi = [[min(grid,v) for v in row] for row in product(hi,hi,grid,grid-1)]
    return lo[-1],hi[-1]


def step(model,t,bits,degree):
    if not t:
        return Q(0),Q(0)
    assert t>0 and degree%2==0 and degree>=2 and min(model)>0
    low,high = propagate(model,t,bits,degree)
    g,h = model[-2:]
    steady = (1/h,1/h,1/h+1/g)
    grid = 1<<bits
    a,b = (steady[-1]-sum(Q(v,grid)*s for v,s in zip(row,steady,strict=True)) for row in (high,low))
    return max(Q(0),a),min(steady[-1],b)


def gap(model,alternative,t,p):
    opts = p['uniformization_bits'],p['uniformization_degree']
    a,b = step(model,t,*opts)
    c,d = step(alternative,t,*opts)
    ceiling = 1/model[-1]-1/alternative[-1]
    return max(Q(0),a-d),min(ceiling,b-c)
