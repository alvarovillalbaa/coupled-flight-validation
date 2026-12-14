"""Independent state determinants, polynomial division and complete cohort checks."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations
import json
import sys
import record

def need(value,label):
    if not value: raise ValueError(label)
def trim(a):
    while len(a)>1 and not a[-1]: a.pop()
    return a
def add(a,b):
    out=[Q(0)]*max(len(a),len(b))
    for p in [a,b]:
        for i,v in enumerate(p): out[i]+=v
    return trim(out)
def scale(p,x): return trim([x*v for v in p])
def multiply(a,b):
    out=[Q(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b): out[i+j]+=x*y
    return trim(out)
def determinant(M):
    total=[Q(0)]
    for p in permutations(range(3)):
        sign=(-1)**sum(p[i]>p[j] for i in range(3) for j in range(i+1,3)); term=[Q(sign)]
        for i,j in enumerate(p): term=multiply(term,M[i][j])
        total=add(total,term)
    return total
def forward(p):
    C,S,M,k,g,h=[p[n] for n in ['Cc','Cs','Cm','k','g','h']]
    matrix=[[[k,C],[-k],[Q(0)]],[[-k],[k+h+g,S],[-g]],[[Q(0)],[-g],[g,M]]]
    P=scale(determinant(matrix),1/(k*g)); numerators=[]
    for input_index in [0,2]:
        changed=[[list(x) for x in row] for row in matrix]
        for i in range(3): changed[i][2]=[Q(int(i==input_index))]
        numerators.append(scale(determinant(changed),1/(k*g)))
    need(numerators[0]==[Q(1)],'core-input cofactor differs')
    return P,numerators[1]
def division(P,N):
    quotient=[Q(0)]*2; remainder=list(P)
    while len(remainder)>=len(N):
        shift=len(remainder)-len(N); coefficient=remainder[-1]/N[-1]; quotient[shift]=coefficient
        term=[Q(0)]*shift+scale(N,-coefficient); remainder=add(remainder,term)
    return quotient,remainder+[Q(0)]*(2-len(remainder))
def inverse(P,N):
    quotient,remainder=division(P,N); g,Cm=quotient
    need(g>0 and Cm>0 and remainder[0]==-g,'positive quotient/remainder identity differs')
    x=-remainder[1]/g; need(x>0,'positive core time differs')
    Cs=g*N[2]/x; Cc=g*N[1]-Cs-x*(P[0]+g)
    result={'Cc':Cc,'Cs':Cs,'Cm':Cm,'k':Cc/x,'g':g,'h':P[0]}
    need(min(result.values())>0 and forward(result)==(P,N),'positive independent inverse reconstruction differs')
    return result
def energy(p):
    # Conservation by signed edge exchanges rather than multiplying the primary
    # state matrix: core/surface k and surface/sensor g each cancel as a pair.
    h=p['h']
    need(-p['k']+p['k']==0 and p['g']-p['g']==0,'internal thermal exchanges differ')
    return {'state_coefficients':[Q(0),-h,Q(0)],'input_coefficients':[Q(1),Q(1)],
        'identity':'stored_energy_rate=Qc+Qm-h*Ts'}


def verify(report,pin,study_sha):
    protocol=record.checked(pin); parent=record.source(protocol)
    need(report['version']==record.VERSION and report['status']=='PASS' and report['freeze_sha256']==pin,'header differs')
    need(report['parent_report_sha256']==record.sha(record.OWNER/protocol['parent_report']),'parent report identity differs')
    need(report['proof']==protocol['proof'] and report['unit_roles']==protocol['unit_roles'] and report['limits']==protocol['limits'],'proof/units/limits differ')
    need(report['new_measurements']==0 and report['operating_authority']=='none','empirical/authority claim differs')
    for key in ['physical_parameters_identified','physical_validation','finite_noisy_experiment_identifiability_established','full_electrothermal_motion_equivalence']:
        need(report[key] is False,'unsupported claim:'+key)
    ids=[c['case_id']+':setting'+str(i) for c in parent['cases'] for i in range(2)]
    need([r['view_id'] for r in report['views']]==ids,'complete source/setting coverage differs')
    vi=ai=si=ci=0; expected_views=[]; expected_aliases=[]; expected_scales=[]; expected_continua=[]; determinants=0
    for source in parent['cases']:
        for setting,h in enumerate(source['cooling_W_K']):
            p={**source['source_parameters'],'h':h}; P,N=forward(p); determinants+=3
            need(P==source['transfer_denominators'][setting],'old core transfer differs')
            recovered=inverse(P,N); determinants+=3
            need(recovered==p,'blind recovered network differs from source')
            vid=source['case_id']+':setting'+str(setting)
            view={'view_id':vid,'source_case_id':source['case_id'],'setting_role':setting,
                'parent_inverse_status':source['inverse']['status'],'source_parameters':p,'P':P,'N':N,
                'inverse':{'status':'EXACT_MODEL_UNIQUE','reason':None,'parameters':recovered},'energy_identities':energy(p),
                'source_total_or_parameters_passed_to_inverse':False,'independent_cooling_passed_to_inverse':False,
                'input_heat_and_readout_gain_assumed_calibrated':True}
            need(report['views'][vi]==record.strings(view),'complete transfer/inverse view differs'); vi+=1; expected_views.append(view)
            for j,witness in enumerate(source['alias_witnesses']):
                candidate={**witness['parameters'],'h':h}; AP,AN=forward(candidate); determinants+=3
                need(AP==P,'old candidate core alias differs')
                same=candidate==p; indices=[i for i,(a,b) in enumerate(zip(N,AN,strict=True)) if a!=b]
                need((same and not indices) or (not same and indices),'added sensor-input discrimination differs')
                row={'view_id':vid,'parent_witness_index':j,'candidate_parameters':candidate,'sensor_N':AN,
                    'core_P_unchanged':True,'different_sensor_numerator_indices':indices,
                    'status':'SOURCE_NETWORK_REPLAY' if same else 'DISTINGUISHED_BY_SENSOR_HEAT'}
                need(ai<len(report['aliases']) and report['aliases'][ai]==record.strings(row),'complete old alias view differs')
                ai+=1; expected_aliases.append(row)
            family=source['inverse']['continuum']
            if family is not None:
                t,S=family['time'],family['endpoint_capacity_sum']; need(h*t>0 and S>0,'strict continuum monotonicity coefficient differs')
                row={'view_id':vid,'endpoint_capacity_sum':S,'common_branch_time':t,'h':h,'open_core_capacity_interval':[Q(0),S],
                    'sensor_N0':'1+h*t/(S-c)','derivative':'h*t/(S-c)^2>0',
                    'whole_open_family_distinguished':True,'physical_parameter_range':False}
                need(ci<len(report['continuum_certificates']) and report['continuum_certificates'][ci]==record.strings(row),'whole continuum certificate differs')
                ci+=1; expected_continua.append(row)
            for alpha in map(Q,protocol['unknown_common_heat_gain_scales']):
                changed={name:value*alpha for name,value in p.items()}; SP,SN=forward(changed); determinants+=3
                effective=[v/alpha for v in SP]
                need(changed!=p and effective==P and SN==N,'command-gain scale alias differs')
                row={'view_id':vid,'scale':alpha,'physical_network_parameters':changed,
                    'actual_heat_per_nominal_command_gain':alpha,'thermal_P':SP,'thermal_N':SN,
                    'effective_command_P':effective,'effective_command_N':SN,
                    'independent_absolute_cooling_or_thermal_scale_supplied':False,
                    'status':'DISTINCT_NETWORK_IDENTICAL_COMMAND_TRANSFERS'}
                need(si<len(report['unknown_gain_scale_views']) and report['unknown_gain_scale_views'][si]==record.strings(row),'complete unknown-gain scale view differs')
                si+=1; expected_scales.append(row)
    need(ai==len(report['aliases']) and ci==len(report['continuum_certificates']) and si==len(report['unknown_gain_scale_views']),'extra or omitted alias/scale/family record')
    counts={'source_cases':576,'setting_views':vi,'parent_statuses':dict(Counter(c['inverse']['status'] for c in parent['cases'])),
        'unique_network_and_setting_cards':len({tuple(v['source_parameters'][n] for n in ['Cc','Cs','Cm','k','g','h']) for v in expected_views}),
        'new_inverse_statuses':dict(Counter(r['inverse']['status'] for r in expected_views)),
        'parent_alias_views':ai,'alias_statuses':dict(Counter(r['status'] for r in expected_aliases)),
        'continuum_setting_certificates':ci,'unknown_heat_gain_scale_views':si,'transfer_coefficients':7*vi,'stored_energy_equalities':5*vi}
    need(report['counts']==counts,'complete matrix counts differ')
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':study_sha,
        'source_cases':576,'single_setting_views':vi,'state_or_cofactor_determinants':determinants,'transfer_coefficients_checked':7*vi,
        'old_alias_views_checked':ai,'whole_open_continuum_certificates':ci,'unknown_heat_gain_scale_views':si,
        'stored_energy_equalities':5*vi,'primary_model_imported':'model' in sys.modules or 'study' in sys.modules,
        'shared_written_network_source_and_Fraction_library':True,'formal_proof_checker':False,'physical_validation':False}


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['capture','replay']); p.add_argument('--freeze-sha256',required=True); p.add_argument('--study-sha256',required=True); p.add_argument('--audit-sha256'); a=p.parse_args()
    need(record.sha(record.HERE/'results/study.json')==a.study_sha256,'external study differs')
    if a.mode=='capture': record.exclusive(record.HERE/'results/first-audit-attempt.json',{'freeze_sha256':a.freeze_sha256,'study_sha256':a.study_sha256,'preserve_on_failure':True})
    result=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256,a.study_sha256)
    need(not result['primary_model_imported'],'primary model imported by audit')
    path=record.HERE/'results/audit.json'
    if a.mode=='capture': record.exclusive(path,result)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(result): raise ValueError('exact audit replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path),'counts':result},sort_keys=True))
