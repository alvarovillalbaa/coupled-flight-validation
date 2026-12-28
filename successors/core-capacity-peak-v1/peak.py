"""Certify the peak and cumulative absolute impulse for bounded signed heat."""

from fractions import Fraction as Q
from functools import cache
from math import ceil

from sources import AMBIGUOUS, FINITE, OPEN, primary, record


def directed(lo,hi,bits):
    grid = 1<<bits
    return Q((lo*grid).__floor__(),grid), Q(ceil(hi*grid),grid)


def observations(p,model,alternative):
    """Original-minus-modified step and impulse at the sensor."""
    g,h = model[-2:]
    steady = (1/h,1/h,1/h+1/g)
    c = model[2]
    bits,degree = p['primary_bits'],p['primary_degree']
    rounding = p['smallest_reported_interval_bits']
    grid = 1<<bits

    @cache
    def at(time):
        if time==0:
            return (Q(0),Q(0)),(Q(0),Q(0))
        lo,hi = primary.propagate(model,time,bits,degree)
        alo,ahi = primary.propagate(alternative,time,bits,degree)
        a,b = (sum(Q(x-y,grid)*s for x,y,s in zip(r1,r2,steady,strict=True))
               for r1,r2 in ((alo,hi),(ahi,lo)))
        q = directed(max(Q(0),a),b,rounding)
        derivative = directed(Q(lo[-1]-ahi[-1],grid)/c,Q(hi[-1]-alo[-1],grid)/c,rounding)
        return q,derivative

    return at


def mode_bracket(at,bits,horizon):
    grid = 1<<bits
    lo = grid
    while at(Q(lo,grid))[1][0]<=0 and lo>1:
        lo //= 2
    record.need(at(Q(lo,grid))[1][0]>0,'positive step-gap derivative before mode')
    hi = lo*2
    while at(Q(hi,grid))[1][1]>=0 and hi<horizon*grid:
        if at(Q(hi,grid))[1][0]>0:
            lo = hi
        hi = min(hi*2,horizon*grid)
    record.need(at(Q(hi,grid))[1][1]<0,'negative step-gap derivative after mode')
    while hi-lo>1:
        middle = (lo+hi)//2
        a,b = at(Q(middle,grid))[1]
        if a>0:
            lo = middle
        elif b<0:
            hi = middle
        else:
            # Strict signs at adjacent grid points also cover a grid-aligned mode.
            left,right = middle-1,middle+1
            if left>lo and at(Q(left,grid))[1][0]>0:
                lo = left
            if right<hi and at(Q(right,grid))[1][1]<0:
                hi = right
            break
    return Q(lo,grid),Q(hi,grid)


def peak_bounds(at,mode):
    lo,hi = mode
    ql,dl = at(lo)
    qr,dr = at(hi)
    record.need(0<ql[0]<=ql[1] and 0<dl[0]<=dl[1] and dr[1]<0,'directed mode signs')
    z = (hi-lo)*dl[1]/ql[0]
    record.need(0<=z<1,'finite rational log-tangent upper bound')
    witness_lag,witness_value = max(((lo,ql[0]),(hi,qr[0])),key=lambda item:item[1])
    return (witness_value,ql[1]/(1-z)), (witness_lag,witness_value)


def finite_envelope(time,at,mode,peak,switch):
    q,_ = at(Q(time))
    lo = q[0]
    hi = q[1] if time<=mode[0] else 2*peak[1]-q[0]
    # A waveform can always use a step. A reversal at the selected lag
    # is another constructive lower witness when that lag lies in the run.
    lag,value = switch
    if time>=lag and 2*value-q[1]>lo:
        return (2*value-q[1],hi),lag
    return (lo,hi),None


def first_time(target,at,mode,peak,switch,horizon):
    def value(t):
        return finite_envelope(t,at,mode,peak,switch)

    lo,hi = 0,ceil(mode[1])
    low_interval,_ = value(lo)
    high_interval,lag = value(hi)
    while high_interval[0]<=target and hi<horizon:
        if high_interval[1]<=target:
            lo,low_interval = hi,high_interval
        hi = min(hi*2,horizon)
        high_interval,lag = value(hi)
    if high_interval[0]<=target:
        return None
    while hi-lo>1:
        mid = (lo+hi)//2
        interval,mid_lag = value(mid)
        if interval[0]>target:
            hi,high_interval,lag = mid,interval,mid_lag
        elif interval[1]<=target:
            lo,low_interval = mid,interval
        else:
            break
    return {'time_bracket_s':[lo,hi],'lower_time_optimal_gain_upper_K_per_W':low_interval[1],
            'upper_time_attainable_gain_lower_K_per_W':high_interval[0],
            'upper_time_switch_lag_s':lag}


def status(peak,target):
    if 2*peak[1]<=target:
        return AMBIGUOUS
    if 2*peak[0]>target:
        return FINITE
    return OPEN
