"""Positive uniformization and outward integer matrix squaring."""
from fractions import Fraction as Q
from functools import lru_cache
from math import factorial
def multiply(a,b): return [[sum(a[i][r]*b[r][j] for r in range(3)) for j in range(3)] for i in range(3)]
def generator(p):
    Cc,Cs,Cm,k,g,h=p
    return [[-k/Cc,k/Cc,Q(0)],[k/Cs,-(k+h+g)/Cs,g/Cs],[Q(0),g/Cm,-g/Cm]]
def exponential(p,t,bits=96,degree=20):
    if t<0 or any(v<=0 for v in p) or degree<2 or degree%2 or bits<1: raise ValueError('positive model/even Taylor degree/grid')
    A=generator(p); lam=max(-A[i][i] for i in range(3)); B=[[Q(i==j)+A[i][j]/lam for j in range(3)] for i in range(3)]
    if any(v<0 for row in B for v in row) or any(sum(row)>1 for row in B): raise ValueError('substochastic uniformization')
    u=lam*t; k=0
    while u>Q(1,8): u/=2; k+=1
    I=[[Q(i==j) for j in range(3)] for i in range(3)]; term=I; total=[row[:] for row in I]
    for n in range(1,degree+1):
        term=[[v*u/n for v in row] for row in multiply(term,B)]; total=[[total[i][j]+term[i][j] for j in range(3)] for i in range(3)]
    term=Q(1); high=Q(1)
    for n in range(1,degree+1): term*=-u/n; high+=term
    low=high-term*u/(degree+1); tail=u**(degree+1)/factorial(degree+1)/(1-u/(degree+2)); S=2**bits
    def down(v): z=v*S; return z.numerator//z.denominator
    def up(v): return -down(-v)
    lo=[[max(0,down(low*v)) for v in row] for row in total]; hi=[[min(S,up(high*v+tail)) for v in row] for row in total]
    for _ in range(k):
        lo=[[sum(lo[i][r]*lo[r][j] for r in range(3))//S for j in range(3)] for i in range(3)]
        hi=[[min(S,(sum(hi[i][r]*hi[r][j] for r in range(3))+S-1)//S) for j in range(3)] for i in range(3)]
    return lo,hi
@lru_cache(maxsize=8192)
def response(p,t,bits=96,degree=20,padding=Q(1,10**12)):
    if t<0 or any(v<=0 for v in p): raise ValueError('positive model/nonnegative time')
    if t==0: return tuple((Q(0),Q(0)) for _ in range(3))
    lo,hi=exponential(p,t,bits,degree); g,h=p[4],p[5]; steady=[1/h,1/h,1/h+1/g]; S=2**bits; result=[]
    for i in range(3):
        lower=max(Q(0),steady[i]-sum(Q(hi[i][j],S)*steady[j] for j in range(3))-padding)
        upper=min(steady[i],steady[i]-sum(Q(lo[i][j],S)*steady[j] for j in range(3))+padding)
        if lower>upper: raise ValueError('response interval contradiction')
        result.append((lower,upper))
    return tuple(result)
