"""Blind finite-data inverse. No source parameters, transfers or eigenvalues enter it."""
from fractions import Fraction as Q
from interval import I,box,det,solve,poly,evaluate,sqrt_bounds,logarithm

NAMES=('Cc','Cs','Cm','k','g','h')

def cauer(B,D):
    """Driving-point extraction in ascending coefficients; works on rationals/boxes."""
    b0,b1,b2=B; d0,d1,d2,d3=D
    Cm=d3/b2; g=(d2-Cm*b1)/b2
    R10=d0-g*b0; R11=d1-Cm*b0-g*b1
    Cs=-g*g*b2/R11; L=(-g*g*b1-Cs*R10)/R11
    R20=-g*g*b0-L*R10; k=-R20/R10; Cc=k*R11/R10
    return (Cc,Cs,Cm,k,g,L-g-k)

def roots(c,width_bits=112,max_iterations=160):
    # Derivative critical points of the midpoint polynomial only choose test points.
    # Interval signs, not these approximate critical points, certify all roots.
    a,b=c[2].mid(),c[1].mid(); delta=a*a-3*b
    lo,hi=sqrt_bounds(delta); d=(lo+hi)/2
    points=[Q(0),(-a-d)/3,(-a+d)/3,Q(1)]
    if not all(points[i]<points[i+1] for i in range(3)): raise ArithmeticError('ROOT_TEST_POINTS_OUTSIDE_UNIT_INTERVAL')
    signs=[-1,1,-1,1]
    def sign(x):
        v=evaluate(c+[I(1)],x)
        return 1 if v.lo>0 else -1 if v.hi<0 else 0
    if [sign(x) for x in points]!=signs: raise ArithmeticError('ROOT_SIGNS_UNRESOLVED')
    out=[]
    for j in range(3):
        a,b=points[j:j+2]; sa=signs[j]
        for _ in range(max_iterations):
            if b-a<=Q(1,1<<width_bits): break
            m=(a+b)/2; sm=sign(m)
            if sm==sa: a=m
            elif sm==-sa: b=m
            else:
                left,right=(a+m)/2,(m+b)/2
                sl,sr=sign(left),sign(right)
                if sl==sa: a=left
                if sr==-sa: b=right
                if sl!=sa and sr!=-sa: raise ArithmeticError('ROOT_PRECISION_UNRESOLVED')
        if b-a>Q(1,1<<width_bits): raise ArithmeticError('ROOT_ITERATION_LIMIT')
        if not 0<a<b<1: raise ArithmeticError('ROOT_NOT_STRICTLY_INTERIOR')
        out.append(I(a,b))
    return out

def finite(observations,q,spacing,budget=Q(0)):
    """Enclose every matching positive network, conditional on the declared model.

    CERTIFIED is a conditional enclosure, not existence or noisy point uniqueness.
    A refusal is a numerical outcome, not a mathematical impossibility assertion.
    """
    if len(observations)!=7 or q<=0 or spacing<=0 or budget<0: raise ValueError('seven readings,positive calibrated heat/time,nonnegative error')
    y=[I(a-budget,b+budget) for a,b in observations]
    m=[y[j+1]-y[j] for j in range(6)]; H=[[m[i+j] for j in range(3)] for i in range(3)]
    hd=det(H)
    base={'hankel_determinant':hd.pair()}
    try:
        if hd.lo<=0: raise ArithmeticError('HANKEL_POSITIVITY_UNRESOLVED')
        c=solve(H,[-m[3],-m[4],-m[5]])
        z=roots(c); w=solve([[v**j for v in z] for j in range(3)],m[:3])
        if any(v.lo<=0 for v in w): raise ArithmeticError('WEIGHT_POSITIVITY_UNRESOLVED')
        rates=[I(-logarithm(v.hi).hi/spacing,-logarithm(v.lo).lo/spacing) for v in z]
        residues=[a*l/(q*(1-b)) for a,l,b in zip(w,rates,z,strict=True)]
        D=[I(1)]
        for l in rates: D=poly(D,[l,I(1)])
        B=[I(0) for _ in range(3)]
        for i,r in enumerate(residues):
            p=[I(1)]
            for j,l in enumerate(rates):
                if i!=j: p=poly(p,[l,I(1)])
            B=[a+r*b for a,b in zip(B,p,strict=True)]
        parameters=cauer(B,D)
        if any(v.lo<=0 for v in parameters): raise ArithmeticError('PARAMETER_POSITIVITY_UNRESOLVED')
        return dict(base,status='CERTIFIED_CONDITIONAL_ENCLOSURE',coefficients=[v.pair() for v in c],roots=[v.pair() for v in z],weights=[v.pair() for v in w],rates=[v.pair() for v in rates],residues=[v.pair() for v in residues],B=[v.pair() for v in B],D=[v.pair() for v in D],parameters={n:v.pair() for n,v in zip(NAMES,parameters,strict=True)})
    except ArithmeticError as exc:
        return dict(base,status='NUMERICALLY_UNRESOLVED',reason=str(exc))
