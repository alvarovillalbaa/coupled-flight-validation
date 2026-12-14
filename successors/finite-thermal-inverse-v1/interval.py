"""Outward dyadic arithmetic. Shared certificate arithmetic, not independent libraries."""
from fractions import Fraction as Q
from math import isqrt

BITS=320
SCALE=1<<BITS

def down(x):
    x=Q(x)*SCALE
    return Q(x.numerator//x.denominator,SCALE)

def up(x): return -down(-Q(x))

class I:
    __slots__=('lo','hi')
    def __init__(self,lo,hi=None):
        self.lo=down(lo); self.hi=up(lo if hi is None else hi)
        if self.lo>self.hi: raise ValueError('reversed interval')
    def __add__(self,b):
        b=box(b); return I(self.lo+b.lo,self.hi+b.hi)
    __radd__=__add__
    def __neg__(self): return I(-self.hi,-self.lo)
    def __sub__(self,b): return self+-box(b)
    def __rsub__(self,b): return box(b)+-self
    def __mul__(self,b):
        b=box(b); v=[x*y for x in (self.lo,self.hi) for y in (b.lo,b.hi)]
        return I(min(v),max(v))
    __rmul__=__mul__
    def __truediv__(self,b):
        b=box(b)
        if b.lo<=0<=b.hi: raise ArithmeticError('DIVISOR_CONTAINS_ZERO')
        return self*I(1/b.hi,1/b.lo)
    def __rtruediv__(self,b): return box(b)/self
    def __pow__(self,n):
        if n<0: return 1/(self**(-n))
        a=I(1)
        for _ in range(n): a=a*self
        return a
    def mid(self): return (self.lo+self.hi)/2
    def pair(self): return [str(self.lo),str(self.hi)]
    def contains(self,x): return self.lo<=x<=self.hi

def box(x): return x if isinstance(x,I) else I(x)
def read(x): return I(Q(x[0]),Q(x[1]))
def det(a):
    return (
        a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])-
        a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])+
        a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]))
def solve(a,b):
    d=det(a); out=[]
    for j in range(3):
        c=[[b[i] if k==j else a[i][k] for k in range(3)] for i in range(3)]
        out.append(det(c)/d)
    return out
def poly(a,b):
    out=[I(0) for _ in range(len(a)+len(b)-1)]
    for i,x in enumerate(a):
        for j,y in enumerate(b): out[i+j]=out[i+j]+x*y
    return out
def evaluate(c,x):
    z=I(0)
    for a in reversed(c): z=z*x+a
    return z
def sqrt_bounds(x,bits=160):
    if x<0: raise ArithmeticError('NEGATIVE_DISCRIMINANT')
    s=1<<bits; a=x*s*s; n=isqrt(a.numerator//a.denominator)
    return Q(n,s),Q(n+1,s)
def logarithm(x,terms=160):
    """ln(x) for a positive rational point, range reduction and atanh tail."""
    if x<=0: raise ArithmeticError('NONPOSITIVE_LOG')
    def series(z):
        v=I((z-1)/(z+1)); v2=v*v; term=v; total=I(0)
        for j in range(terms):
            total=total+term/(2*j+1); term=term*v2
        tail=2*term/(2*terms+1)/(1-v2)
        return I((2*total).lo,(2*total+tail).hi)
    exponent=0
    while x<1: x*=2; exponent-=1
    while x>=2: x/=2; exponent+=1
    return series(x)+exponent*series(Q(2))
