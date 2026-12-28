"""Primary seven readings; reused pinned positive exponential, new affine recurrence."""
from fractions import Fraction as Q
import record
from interval import I

old=record.module('_finite_positive_exponential',record.PARENT/'numeric.py')
def readings(p,protocol):
    cfg=protocol['primary']; bits=cfg['exponential_bits']; scale=1<<bits
    lo,hi=old.exponential(p,Q(protocol['spacing_s']),bits,cfg['positive_taylor_degree'])
    E=[[I(Q(lo[i][j],scale),Q(hi[i][j],scale)) for j in range(3)] for i in range(3)]
    steady=[1/p[5],1/p[5],1/p[5]+1/p[4]]
    v=[I(steady[i])-sum((E[i][j]*steady[j] for j in range(3)),I(0)) for i in range(3)]
    x=[I(0) for _ in range(3)]; q=Q(protocol['step_W']); padding=Q(cfg['computational_padding_K'])
    out=[(Q(0),Q(0))]
    for _ in range(6):
        x=[sum((E[i][j]*x[j] for j in range(3)),v[i]) for i in range(3)]
        y=q*x[2]; out.append((max(Q(0),y.lo-padding),y.hi+padding))
    return out
