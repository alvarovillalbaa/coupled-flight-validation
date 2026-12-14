"""Independent signed Taylor/center-radius exponential and complete cohort audit."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
import json
from math import factorial
import sys
import record
def need(x,message):
    if not x: raise ValueError(message)
def poly(a,b):
    result=[Q(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): result[i+j]+=x*y
    return result
def transfers(p):
    Cc,Cs,Cm,k,g,h=p; a=[k,Cc]; b=[k+h+g,Cs]; c=[g,Cm]
    bc=poly(b,c); bc[0]-=g*g; determinant=poly(a,bc)
    for i,x in enumerate(c): determinant[i]-=k*k*x
    cofactor=poly(a,b); cofactor[0]-=k*k
    return [v/(k*g) for v in determinant],[v/(k*g) for v in cofactor]
@lru_cache(maxsize=8192)
def independent_response(p,t,bits=112,degree=24):
    need(t>=0 and all(v>0 for v in p),'positive model/nonnegative time')
    if t==0: return tuple((Q(0),Q(0)) for _ in range(3))
    Cc,Cs,Cm,k,g,h=p; capacity=[Cc,Cs,Cm]; K=[[k,-k,Q(0)],[-k,k+h+g,-g],[Q(0),-g,g]]
    A=[[-K[i][j]/capacity[i] for j in range(3)] for i in range(3)]; norm=max(sum(map(abs,row)) for row in A); r=norm*t; dt=t; scaling=0
    while r>Q(1,16): r/=2; dt/=2; scaling+=1
    B=[[v*dt for v in row] for row in A]; term=[[Q(i==j) for j in range(3)] for i in range(3)]; total=[row[:] for row in term]
    for n in range(1,degree+1):
        nxt=[[sum(term[i][m]*B[m][j] for m in range(3))/n for j in range(3)] for i in range(3)]; term=nxt
        total=[[total[i][j]+term[i][j] for j in range(3)] for i in range(3)]
    tail=r**(degree+1)/factorial(degree+1)/(1-r/(degree+2)); S=2**bits
    mid=[[int((v*S).numerator//(v*S).denominator) for v in row] for row in total]; q=tail*S; radius=(q.numerator+q.denominator-1)//q.denominator+1; rad=[[radius]*3 for _ in range(3)]
    for _ in range(scaling):
        nxtmid=[[sum(mid[i][m]*mid[m][j] for m in range(3))//S for j in range(3)] for i in range(3)]
        nxtrad=[]
        for i in range(3):
            row=[]
            for j in range(3):
                z=sum(abs(mid[i][m])*rad[m][j]+rad[i][m]*abs(mid[m][j])+rad[i][m]*rad[m][j] for m in range(3)); row.append((z+S-1)//S+1)
            nxtrad.append(row)
        mid,rad=nxtmid,nxtrad
    steady=[1/h,1/h,1/h+1/g]; result=[]
    for i in range(3):
        center=steady[i]-sum(Q(mid[i][j],S)*steady[j] for j in range(3)); radius=sum(Q(rad[i][j],S)*steady[j] for j in range(3))
        result.append((max(Q(0),center-radius),min(steady[i],center+radius)))
    return tuple(result)
def expected_report(report,pin,p,tape):
    old=record.parent(); cfg=record.load(record.HERE/'inputs.json'); need(set(tape)=={'responses','views','pairs','decisions'},'complete tape sections')
    observed=tape['responses']; keys={}; parameters=[]; views=[]; groups=Counter(); diagnostics=Counter(); checked=0; coefficient_checks=0
    def register(key):
        nonlocal checked
        if key in keys: return keys[key]
        i=len(keys); need(i<len(observed),'all response cards'); card=observed[i]
        need(set(card)=={'parameters','temperature_boxes_K_per_W','maximum_width_K_per_W','numerical_width_status'} and record.parameters(card['parameters'])==key,'response parameter/order identity')
        need(len(card['temperature_boxes_K_per_W'])==len(cfg['sample_times_s']),'all response times'); widths=[]; ss=[1/key[5],1/key[5],1/key[5]+1/key[4]]
        for time,boxes in zip(cfg['sample_times_s'],card['temperature_boxes_K_per_W'],strict=True):
            need(len(boxes)==3,'all thermal nodes'); true=independent_response(key,Q(time),p['audit']['bits'],p['audit']['signed_taylor_degree'])
            for j,((lo,hi),(a,b)) in enumerate(zip((tuple(map(Q,x)) for x in boxes),true,strict=True)):
                need(0<=lo<=a<=b<=hi<=ss[j],'independent response not contained in primary interval'); widths.append(hi-lo); checked+=1
                if Q(time)==0: need(lo==hi==0,'analytic zero initial state')
        width=max(widths); state='WITHIN_REGISTERED_NUMERICAL_WIDTH' if width<=Q(p['primary']['maximum_response_width_K_per_W']) else 'NUMERICAL_WIDTH_OPEN'
        need(Q(card['maximum_width_K_per_W'])==width and card['numerical_width_status']==state,'response width diagnostic')
        keys[key]=i; parameters.append(key); diagnostics[state]+=1; return i
    lookup={v['view_id']:v for v in old['views']}
    for v in old['views']:
        key=record.parameters(v['source_parameters']); P,N=transfers(key); coefficient_checks+=7
        need(record.pack([P,N])==[v['P'],v['N']],'independent source state/cofactor transfer')
        views.append({'view_id':v['view_id'],'source_case_id':v['source_case_id'],'setting_role':v['setting_role'],'response_index':register(key)})
    need(tape['views']==views,'complete source-view roles')
    by_view={v['view_id']:v['response_index'] for v in views}; pairs=[]
    for old_a in old['aliases']:
        v=lookup[old_a['view_id']]; source=record.parameters(v['source_parameters']); candidate=record.parameters(old_a['candidate_parameters']); P,N=transfers(candidate); coefficient_checks+=7
        need(record.pack(P)==v['P'] and record.pack(N)==old_a['sensor_N'] and old_a['core_P_unchanged'],'independent old alias transfer')
        same=candidate==source; need(same==(old_a['status']=='SOURCE_NETWORK_REPLAY'),'exact identity-control label')
        s,c=by_view[v['view_id']],register(candidate); distances=[]
        for ti in range(len(cfg['sample_times_s'])):
            if same or ti==0: distances.append([Q(0),Q(0)]); continue
            cl,ch=map(Q,observed[c]['temperature_boxes_K_per_W'][ti][2]); sl,sh=map(Q,observed[s]['temperature_boxes_K_per_W'][ti][2]); a,b=cl-sh,ch-sl
            distances.append([max(Q(0),a,-b),max(abs(a),abs(b))])
        d=abs((1/candidate[5]+1/candidate[4])-(1/source[5]+1/source[4])); distances.append([d,d])
        pairs.append({'view_id':old_a['view_id'],'parent_witness_index':old_a['parent_witness_index'],'parent_alias_status':old_a['status'],
            'source_response_index':s,'candidate_response_index':c,'parameters_identical':same,'distance_boxes_K_per_W':distances})
    need(len(keys)==len(observed) and record.pack(pairs)==tape['pairs'],'complete response/pair/distance matrix')
    expected=[]
    for i,pair in enumerate(pairs):
        for ai,pi,bi in product(range(2),range(6),range(3)):
            q=Q(cfg['sensor_heat_steps_W'][ai]); B=Q(cfg['point_error_halfwidths_K'][bi]); profile=cfg['protocols'][pi]
            lower=max(q*pair['distance_boxes_K_per_W'][j][0] for j in profile['distance_slots']); upper=max(q*pair['distance_boxes_K_per_W'][j][1] for j in profile['distance_slots'])
            code=0 if upper<=2*B else 1 if lower>2*B else 2
            expected.append([i,ai,pi,bi,code]); groups[pair['parent_alias_status'],ai,pi,bi,code]+=1
    need(tape['decisions']==expected,'complete finite/noise decision tape')
    grouped=[]
    for status in cfg['parent_alias_statuses']:
        for ai,q in enumerate(cfg['sensor_heat_steps_W']):
            for pi,profile in enumerate(cfg['protocols']):
                for bi,B in enumerate(cfg['point_error_halfwidths_K']):
                    grouped.append({'parent_alias_status':status,'sensor_heat_W':Q(q),'profile_id':profile['id'],'error_halfwidth_K':Q(B),
                        'pairs':sum(groups[status,ai,pi,bi,c] for c in range(3)),**{name:groups[status,ai,pi,bi,c] for name,c in cfg['status_codes'].items()}})
    counts={'source_cases':576,'source_setting_roles':len(views),'unique_source_network_settings':len({v['response_index'] for v in views}),
        'old_alias_roles':len(pairs),'parent_alias_statuses':dict(Counter(v['parent_alias_status'] for v in pairs)),'unique_response_parameter_sets':len(observed),
        'temperature_scalar_intervals':12*len(observed),'finite_response_times':len(cfg['sample_times_s']),'decision_roles':len(expected),
        'decision_statuses':{k:sum(v[4]==c for v in expected) for k,c in cfg['status_codes'].items()},'complete_strata':len(grouped),'response_width_statuses':dict(diagnostics)}
    result={'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'parent_study_sha256':record.PINS['results/study.json'],'parent_audit_sha256':record.PINS['results/audit.json'],
        'counts':counts,'groups':grouped,'tape':report['tape'],'unit_roles':p['units'],'limits':p['limits'],'new_measurements':0,
        'physical_parameters_identified':False,'finite_sample_global_inverse_established':False,'physical_noise_or_heat_delivery_calibrated':False,
        'optimal_or_continuous_maximum_experiment':False,'physical_validation':False,'native_simulator_admitted':False,'full_electrothermal_motion_equivalence':False,'operating_authority':'none'}
    return result,checked,coefficient_checks
def verify(report,pin,study_sha,supplied_tape=None):
    p=record.checked(pin); need(not any(x in sys.modules for x in ['model','numeric','study']),'new primary imported')
    tape=record.read_tape(report['tape']) if supplied_tape is None else supplied_tape
    expected,checks,coefficients=expected_report(report,pin,p,tape); need(report==record.pack(expected),'complete finite heat/source/decision/claim report differs')
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':study_sha,'summary':expected['counts'],
        'independent_scalar_response_enclosures_contained':checks,'independent_state_cofactor_coefficients':coefficients,'pair_distance_intervals_rebuilt':5*len(tape['pairs']),
        'complete_decision_roles_rebuilt':len(tape['decisions']),'new_primary_imported':False,'pure_parameter_time_response_cache':True,
        'shared_network_Fraction_serialization_and_sources':True,'formal_proof_checker':False,'physical_validation':False}
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['capture','replay']); parser.add_argument('--freeze-sha256',required=True); parser.add_argument('--study-sha256',required=True); parser.add_argument('--audit-sha256'); a=parser.parse_args()
    need(record.sha(record.HERE/'results/study.json')==a.study_sha256,'external study identity')
    if a.mode=='capture': record.write(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    obj=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256,a.study_sha256); path=record.HERE/'results/audit.json'
    if a.mode=='capture': record.write(path,obj)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(obj): raise ValueError('exact audit replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path),'summary':obj['summary']},sort_keys=True))
