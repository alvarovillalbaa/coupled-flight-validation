"""Inverse quadratic certificates and a nonloading first-order readout state."""
from fractions import Fraction as Q
import math

ALPHA=Q(3,5);BETA=1-ALPHA

def sqrt_bracket(d):
    d=Q(d)
    if d<0:raise ValueError('nonnegative radicand required')
    scale=2**80;n=math.isqrt(d.numerator*scale*scale//d.denominator)
    lo=Q(n,scale);hi=lo if lo*lo==d else lo+Q(1,scale)
    return lo,hi

def candidates(poles,h):
    poles=tuple(map(Q,poles));h=Q(h)
    if len(poles)!=3 or min(poles)<=0 or h<=0:raise ValueError('three positive real poles and known positive h required')
    rows=[];seen={}
    for sensor_index,sensor in enumerate(poles):
        thermal=[p for i,p in enumerate(poles) if i!=sensor_index]
        a,b=sum(thermal,Q(0)),thermal[0]*thermal[1]
        d=a*a-4*b/BETA
        for sign in (-1,1):
            key=f'role-{sensor_index}-root-{sign:+d}'
            row={'id':key,'sensor_pole_index':sensor_index,'root_sign':sign,'tau_s':1/sensor,
                 'thermal_a_s_inv':a,'thermal_b_s_inv2':b,'discriminant_s_inv2':d}
            if d<0:
                rows.append({**row,'status':'NO_REAL_CAPACITY','duplicate_of':None,'parameters':None});continue
            lo,hi=sqrt_bracket(d);u,v=h*a/(2*b),sign*h/(2*b)
            c_interval=sorted((u+v*lo,u+v*hi));factor=ALPHA*BETA*b/h
            g0,g1=factor*(u*u+v*v*d),factor*2*u*v
            if c_interval[0]<=0:raise ArithmeticError('positive root not certified')
            signature=(1/sensor,a,b,sign if d else 0)
            previous=seen.get(signature);seen.setdefault(signature,key)
            row.update({'status':'COMPATIBLE','duplicate_of':previous,
                        'parameters':{'capacity_J_K':{'rational':u,'sqrt_coefficient':v,'radicand':d},
                                      'conductance_W_K':{'rational':g0,'sqrt_coefficient':g1,'radicand':d}},
                        'certificate':{'sqrt_interval':(lo,hi),'capacity_interval_J_K':c_interval,
                                       'conductance_interval_W_K':tuple(factor*x*x for x in c_interval)}})
            rows.append(row)
    return rows

def evaluate(value):return float(value['rational'])+float(value['sqrt_coefficient'])*math.sqrt(float(value['radicand']))

def segments(profile):
    if profile=='step':return [(0,60,100,0),(60,120,100,0)]
    if profile=='pulse':return [(0,60,300,0),(60,120,0,0)]
    if profile=='ramp':return [(0,60,0,Q(10,3)),(60,120,200,0)]
    raise ValueError('unknown probe')

def rhs(state,heat,capacity,conductance,h,tau):
    core,surface,readout,_=state;exchange=conductance*(core-surface)
    return [(heat-exchange)/(.6*capacity),(exchange-h*surface)/(.4*capacity),
            (surface-readout)/tau,h*surface]

def trajectory(candidate,h,profile,step):
    if candidate['status']!='COMPATIBLE' or candidate['duplicate_of'] is not None:raise ValueError('one solve per distinct compatible triple')
    if step not in (.5,.25,.125):raise ValueError('registered dyadic steps required')
    capacity=evaluate(candidate['parameters']['capacity_J_K']);g=evaluate(candidate['parameters']['conductance_W_K'])
    h,tau=float(h),float(candidate['tau_s']);state=[0.]*4;trace=[[0.,*state]];total=Q(0)
    for begin,end,initial,slope in segments(profile):
        duration=end-begin;total+=Q(initial)*duration+Q(slope)*duration**2/2
        for i in range(round(duration/step)):
            local=i*step
            def derivative(y,t):return rhs(y,float(initial)+float(slope)*t,capacity,g,h,tau)
            a=derivative(state,local)
            b=derivative([y+step*z/2 for y,z in zip(state,a)],local+step/2)
            c=derivative([y+step*z/2 for y,z in zip(state,b)],local+step/2)
            d=derivative([y+step*z for y,z in zip(state,c)],local+step)
            state=[y+step*(a0+2*b0+2*c0+d0)/6 for y,a0,b0,c0,d0 in zip(state,a,b,c,d)]
            at=begin+(i+1)*step
            if at%10==0:trace.append([at,*state])
    stored=capacity*(.6*state[0]+.4*state[1]);residual=abs(float(total)-stored-state[3])/max(1.,float(total))
    if len(trace)!=13 or not all(math.isfinite(v) for row in trace for v in row):raise ArithmeticError('incomplete finite trace')
    return {'trace':trace,'input_J':float(total),'stored_J':stored,'rejected_J':state[3],'balance_relative':residual}
