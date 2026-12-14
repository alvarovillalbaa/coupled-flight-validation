"""Positive three-node network, two calibrated heat inputs and a blind inverse."""
from fractions import Fraction as Q

NAMES=('Cc','Cs','Cm','k','g','h')


def forward(parameters):
    if set(parameters)!=set(NAMES) or any(type(parameters[k]) is not Q or parameters[k]<=0 for k in NAMES):
        raise ValueError('six positive exact model parameters required')
    Cc,Cs,Cm,k,g,h=(parameters[n] for n in NAMES); x,y=Cc/k,Cm/g
    P=[h,Cc+Cs+Cm+h*(x+y),Cs*(x+y)+x*Cm+y*Cc+h*x*y,Cs*x*y]
    N=[1+h/g,(Cc*(k+h+g)+k*Cs)/(k*g),Cc*Cs/(k*g)]
    return P,N


def inverse(P,N):
    if len(P)!=4 or len(N)!=3 or any(type(x) is not Q for x in P+N): raise ValueError('exact cubic P and quadratic N required')
    def refuse(reason): return {'status':'OUTSIDE_EXACT_POSITIVE_MODEL','reason':reason,'parameters':None}
    if min(P[0],P[3],N[2])<=0 or N[0]<=1: return refuse('NONPOSITIVE_DC_OR_LEADING_COEFFICIENT')
    h=P[0]; g=h/(N[0]-1); Cm=P[3]/N[2]
    if P[2]!=Cm*N[1]+g*N[2]: return refuse('INCOMPATIBLE_SHARED_DENOMINATOR')
    x=(Cm*N[0]+g*N[1]-P[1])/g
    if x<=0: return refuse('NONPOSITIVE_CORE_BRANCH_TIME')
    Cs=g*N[2]/x; Cc=g*N[1]-Cs-x*(h+g)
    if min(Cs,Cc)<=0: return refuse('NONPOSITIVE_RECOVERED_CAPACITY')
    parameters={'Cc':Cc,'Cs':Cs,'Cm':Cm,'k':Cc/x,'g':g,'h':h}
    if forward(parameters)!=(P,N): return refuse('COMPLETE_RECONSTRUCTION_FAILED')
    return {'status':'EXACT_MODEL_UNIQUE','reason':None,'parameters':parameters}


def energy_identities(p):
    Cc,Cs,Cm,k,g,h=(p[n] for n in NAMES)
    A=[[-k/Cc,k/Cc,Q(0)],[k/Cs,-(k+h+g)/Cs,g/Cs],[Q(0),g/Cm,-g/Cm]]
    B=[[1/Cc,Q(0)],[Q(0),Q(0)],[Q(0),1/Cm]]
    capacities=[Cc,Cs,Cm]
    state=[sum(capacities[i]*A[i][j] for i in range(3)) for j in range(3)]
    inputs=[sum(capacities[i]*B[i][j] for i in range(3)) for j in range(2)]
    if state!=[0,-h,0] or inputs!=[1,1]: raise ValueError('stored-energy input/exchange identity differs')
    return {'state_coefficients':state,'input_coefficients':inputs,'identity':'stored_energy_rate=Qc+Qm-h*Ts'}
