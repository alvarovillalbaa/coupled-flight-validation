"""Signed exponential and certificate audit, without importing forward/inverse/study."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
from math import factorial
import sys
import record
from interval import I,read,det,solve,poly,evaluate

def need(ok,message):
    if not ok: raise ValueError(message)

def transfers(p):
    Cc,Cs,Cm,k,g,h=p
    def mul(a,b):
        c=[Q(0)]*(len(a)+len(b)-1)
        for i,x in enumerate(a):
            for j,y in enumerate(b): c[i+j]+=x*y
        return c
    a,b,c=[k,Cc],[k+h+g,Cs],[g,Cm]
    bc=mul(b,c); bc[0]-=g*g; D=mul(a,bc)
    for j,x in enumerate(c): D[j]-=k*k*x
    B=mul(a,b); B[0]-=k*k
    return B,D

def exact_extract(B,D):
    # Successive quotient and remainder coefficients of the driving-point ladder.
    cm=D[3]/B[2]; conductance=(D[2]-cm*B[1])/B[2]
    remainder=[D[0]-conductance*B[0],D[1]-cm*B[0]-conductance*B[1]]
    capacity=-conductance**2*B[2]/remainder[1]
    constant=(-conductance**2*B[1]-capacity*remainder[0])/remainder[1]
    last=-conductance**2*B[0]-constant*remainder[0]
    coupling=-last/remainder[0]
    return (coupling*remainder[1]/remainder[0],capacity,cm,coupling,conductance,constant-conductance-coupling)

def matrix(p,protocol):
    Cc,Cs,Cm,k,g,h=p; C=[Cc,Cs,Cm]; K=[[k,-k,Q(0)],[-k,k+h+g,-g],[Q(0),-g,g]]
    A=[[-K[i][j]/C[i] for j in range(3)] for i in range(3)]
    bits=protocol['audit']['exponential_bits']; degree=protocol['audit']['signed_taylor_degree']; S=1<<bits
    dt=Q(protocol['spacing_s']); r=max(sum(map(abs,row)) for row in A)*dt; scaling=0
    while r>Q(1,16): r/=2; dt/=2; scaling+=1
    B=[[v*dt for v in row] for row in A]; term=[[Q(i==j) for j in range(3)] for i in range(3)]; total=[row[:] for row in term]
    for n in range(1,degree+1):
        term=[[sum(term[i][m]*B[m][j] for m in range(3))/n for j in range(3)] for i in range(3)]
        total=[[total[i][j]+term[i][j] for j in range(3)] for i in range(3)]
    tail=r**(degree+1)/factorial(degree+1)/(1-r/(degree+2))
    def floor(x): return (x*S).numerator//(x*S).denominator
    mid=[[floor(v) for v in row] for row in total]; t=tail*S; radius=-((-t.numerator)//t.denominator)+1; rad=[[radius]*3 for _ in range(3)]
    for _ in range(scaling):
        nxt=[[sum(mid[i][m]*mid[m][j] for m in range(3))//S for j in range(3)] for i in range(3)]
        error=[[(sum(abs(mid[i][m])*rad[m][j]+rad[i][m]*abs(mid[m][j])+rad[i][m]*rad[m][j] for m in range(3))+S-1)//S+1 for j in range(3)] for i in range(3)]
        mid,rad=nxt,error
    return [[(mid[i][j]-rad[i][j],mid[i][j]+rad[i][j]) for j in range(3)] for i in range(3)],S

def independent_readings(p,protocol):
    E,S=matrix(p,protocol); power=[[(S*int(i==j),S*int(i==j)) for j in range(3)] for i in range(3)]
    steady=[1/p[5],1/p[5],1/p[5]+1/p[4]]; q=Q(protocol['step_W']); out=[(Q(0),Q(0))]
    for _ in range(6):
        result=[]
        for i in range(3):
            row=[]
            for j in range(3):
                l=h=0
                for k in range(3):
                    v=[a*b for a in power[i][k] for b in E[k][j]]; l+=min(v); h+=max(v)
                row.append((l//S,(h+S-1)//S))
            result.append(row)
        power=result
        lo=steady[2]-sum(Q(power[2][j][1],S)*steady[j] for j in range(3))
        hi=steady[2]-sum(Q(power[2][j][0],S)*steady[j] for j in range(3))
        out.append((q*max(Q(0),lo),q*min(steady[2],hi)))
    return out

def exp_negative(v,bits=448,degree=80):
    """Independent scalar alternating series on dyadic integer intervals."""
    need(v>=0,'nonnegative rate'); r=v; squarings=0
    while r>Q(1,16): r/=2; squarings+=1
    S=1<<bits
    def floor(x): return (x*S).numerator//(x*S).denominator
    l,h=floor(r),-floor(-r); tl=th=S; low=high=S
    for n in range(1,degree+2):
        tl,th=tl*l//(S*n),(th*h+S*n-1)//(S*n)
        if n%2: low-=th; high-=tl
        else: low+=tl; high+=th
        if n==degree: even_high=high
    low=max(0,low); high=even_high
    for _ in range(squarings): low,high=low*low//S,(high*high+S-1)//S
    return Q(low,S),Q(high,S)

def certificate(y,q,spacing,budget,r):
    yy=[I(a-budget,b+budget) for a,b in y]; m=[yy[i+1]-yy[i] for i in range(6)]
    H=[[m[i+j] for j in range(3)] for i in range(3)]; hd=det(H)
    need(r['hankel_determinant']==hd.pair(),'Hankel certificate')
    if r['status']=='NUMERICALLY_UNRESOLVED':
        need(set(r)=={'status','reason','hankel_determinant'},'unresolved shape')
        need(r['reason'] in {'HANKEL_POSITIVITY_UNRESOLVED','ROOT_TEST_POINTS_OUTSIDE_UNIT_INTERVAL','NEGATIVE_DISCRIMINANT','ROOT_SIGNS_UNRESOLVED','ROOT_PRECISION_UNRESOLVED','ROOT_ITERATION_LIMIT','ROOT_NOT_STRICTLY_INTERIOR','WEIGHT_POSITIVITY_UNRESOLVED','DIVISOR_CONTAINS_ZERO','PARAMETER_POSITIVITY_UNRESOLVED'},'known numerical refusal')
        if r['reason']=='HANKEL_POSITIVITY_UNRESOLVED': need(hd.lo<=0,'determinant refusal supported')
        return 0
    need(r['status']=='CERTIFIED_CONDITIONAL_ENCLOSURE' and hd.lo>0,'certificate status')
    c=solve(H,[-m[3],-m[4],-m[5]]); need(r['coefficients']==[a.pair() for a in c],'Prony coefficients')
    z=list(map(read,r['roots'])); need(len(z)==3 and all(0<a.lo<a.hi<1 and a.hi-a.lo<=Q(1,1<<112) for a in z) and z[0].hi<z[1].lo and z[1].hi<z[2].lo,'three disjoint interior root brackets')
    for i,a in enumerate(z):
        left,right=evaluate(c+[I(1)],a.lo),evaluate(c+[I(1)],a.hi)
        need((left.hi<0 and right.lo>0) if i%2==0 else (left.lo>0 and right.hi<0),'robust alternating root signs')
    w=solve([[v**j for v in z] for j in range(3)],m[:3]); need(all(a.lo>0 for a in w) and r['weights']==[a.pair() for a in w],'Vandermonde weight extraction')
    rates=list(map(read,r['rates']))
    for a,l in zip(z,rates,strict=True):
        need(l.lo>0 and exp_negative(l.lo*spacing)[0]>=a.hi and exp_negative(l.hi*spacing)[1]<=a.lo,'independent logarithmic rate containment')
    residues=[a*l/(q*(1-b)) for a,l,b in zip(w,rates,z,strict=True)]
    need(r['residues']==[a.pair() for a in residues],'spectral residue extraction')
    D=[I(1)]
    for a in rates: D=poly(D,[a,I(1)])
    B=[I(0) for _ in range(3)]
    for i,a in enumerate(residues):
        term=[I(1)]
        for j,b in enumerate(rates):
            if i!=j: term=poly(term,[b,I(1)])
        B=[x+a*y for x,y in zip(B,term,strict=True)]
    need(r['B']==[a.pair() for a in B] and r['D']==[a.pair() for a in D],'spectral transfer coefficients')
    params=exact_extract(B,D)
    need(r['parameters']=={n:a.pair() for n,a in zip(record.NAMES,params,strict=True)} and all(a.lo>0 for a in params),'driving-point inverse enclosure')
    return 1

def verify(report,pin,study_sha,supplied=None):
    p=record.checked(pin); old=record.parent(); t=record.read_tape(report['tape']) if supplied is None else supplied
    need(not any(n in sys.modules for n in ['forward','inverse','study']),'primary imported into auditor')
    need(set(t)=={'responses','views','pairs'} and t['views']==old['views'] and len(t['responses'])==1328,'complete tape roles')
    counts=Counter(); widths={}; certified=0; samples=0
    for i,(r,source) in enumerate(zip(t['responses'],old['responses'],strict=True)):
        need(r['parameter_index']==i and r['parameters']==source['parameters'] and len(r['inversions'])==3,'parameter order and budgets')
        pars=record.parameters(source['parameters']); B,D=transfers(pars)
        for scale in [Q(1),Q(2),Q(1,7)]: need(exact_extract([scale*x for x in B],[scale*x for x in D])==pars,'exact common-scale driving-point inverse')
        y=[tuple(map(Q,v)) for v in r['observations_K']]
        need(len(y)==7 and y[0]==(0,0),'seven readings/zero initial')
        for (a,b),(l,h) in zip(y,independent_readings(pars,p),strict=True): need(a<=l<=h<=b,'independent sample interval containment'); samples+=1
        for error,v in zip(map(Q,p['point_error_halfwidths_K']),r['inversions'],strict=True):
            certified+=certificate(y,Q(p['step_W']),Q(p['spacing_s']),error,v)
            counts[str(error),v['status'],v.get('reason','')]+=1
            if v['status']=='CERTIFIED_CONDITIONAL_ENCLOSURE':
                relative=[]
                for n,x in zip(record.NAMES,pars,strict=True):
                    a,b=map(Q,v['parameters'][n]); need(a<=x<=b,'source membership only after blind inverse'); relative.append((b-a)/x)
                need(Q(v['maximum_source_relative_width'])==max(relative),'relative width diagnostic')
                widths[str(error)]=max(widths.get(str(error),Q(0)),max(relative))
        if (i+1)%100==0: print(json.dumps({'independently_audited':i+1}),flush=True)
    groups=Counter()
    need(len(t['pairs'])==1944,'all old pair roles')
    for i,(r,old_pair) in enumerate(zip(t['pairs'],old['pairs'],strict=True)):
        need({k:r[k] for k in old_pair}==old_pair and r['pair_index']==i,'parent pair identity')
        s=t['responses'][r['source_response_index']]['observations_K']; c=t['responses'][r['candidate_response_index']]['observations_K']; distances=[]
        for v,w in zip(s,c,strict=True):
            a,b=Q(w[0])-Q(v[1]),Q(w[1])-Q(v[0])
            distances.append([Q(0),Q(0)] if r['parameters_identical'] else [max(Q(0),a,-b),max(abs(a),abs(b))])
        maximum=[max(d[0] for d in distances),max(d[1] for d in distances)]
        need(r['distances_K']==record.pack(distances) and r['maximum_distance_K']==record.pack(maximum),'finite pair intervals')
        decisions=[]
        for error in map(Q,p['point_error_halfwidths_K']):
            code='OVERLAPPING_BOXES' if maximum[1]<=2*error else 'DISJOINT_BOXES' if maximum[0]>2*error else 'ARITHMETIC_UNRESOLVED'
            decisions.append(code); groups[str(error),r['parameters_identical'],code]+=1
        need(r['decisions']==decisions,'complete pair decisions')
    summary=[{'error_halfwidth_K':b,'status':s,'reason':r,'count':n} for (b,s,r),n in sorted(counts.items())]
    pair_groups=[{'error_halfwidth_K':b,'identity_controls':same,**{n:groups[b,same,n] for n in ['OVERLAPPING_BOXES','DISJOINT_BOXES','ARITHMETIC_UNRESOLVED']}} for b in p['point_error_halfwidths_K'] for same in [False,True]]
    expected={'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'parent_study_sha256':record.PINS['results/study.json'],'parent_audit_sha256':record.PINS['results/audit.json'],
        'counts':p['counts'],'inverse_summary':summary,'maximum_relative_enclosure_width':widths,'pair_groups':pair_groups,'tape':report['tape'],
        'global_ideal_finite_sample_uniqueness_in_known_topology':True,'noisy_point_uniqueness_claimed':False,'new_measurements':0,'physical_validation':False,'native_admission':False,'operating_authority':'none','limits':p['limits']}
    need(report==record.pack(expected),'entire report/claims differ')
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':study_sha,'summary':summary,'independent_scalar_sample_containments':samples,'certified_conditional_inverse_cards_checked':certified,'exact_transfer_inversions_including_common_scales':3984,'pair_budget_decisions_rebuilt':5832,'primary_imported':False,'shared_Fraction_interval_primitives_algebra_and_sources':True,'formal_proof_checker':False,'physical_validation':False}

if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('mode',choices=['capture','replay']); a.add_argument('--freeze-sha256',required=True); a.add_argument('--study-sha256',required=True); a.add_argument('--audit-sha256'); x=a.parse_args()
    need(record.sha(record.HERE/'results/study.json')==x.study_sha256,'external study identity')
    if x.mode=='capture': record.write(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':x.freeze_sha256,'study_sha256':x.study_sha256,'preserve_on_failure':True})
    r=verify(record.load(record.HERE/'results/study.json'),x.freeze_sha256,x.study_sha256); path=record.HERE/'results/audit.json'
    if x.mode=='capture': record.write(path,r)
    elif record.sha(path)!=x.audit_sha256 or path.read_bytes()!=record.encoded(r): raise ValueError('exact audit replay differs')
    print(json.dumps({'status':'PASS','audit_sha256':record.sha(path),'summary':r['summary']}))
