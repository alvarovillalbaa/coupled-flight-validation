"""Independent scalar elimination,jump recurrence and energy reconstruction."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import permutations
import record


def mul(a,b):
    out=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return out


def determinant(p,h):
    Cc,Cs,Cm,k,g=[p[n] for n in ['Cc','Cs','Cm','k','g']]
    M=[[[k,Cc],[-k],[F(0)]],[[-k],[k+g+h,Cs],[-g]],[[F(0)],[-g],[g,Cm]]];out=[F(0)]*4
    for cols in permutations(range(3)):
        sign=(-1)**sum(cols[i]>cols[j] for i in range(3) for j in range(i+1,3));term=[F(sign)]
        for i,j in enumerate(cols):term=mul(term,M[i][j])
        for i,x in enumerate(term):out[i]+=x
    return [v/(k*g) for v in out]


def sig(p):
    base=determinant(p,F(0));one=determinant(p,F(1));x=p['Cc']/p['k'];y=p['Cm']/p['g']
    # Product-rule terms from (1+xD) h(t) (1+yD),separate from constant-h determinants.
    hd=[x,x*y,F(0),F(0)]
    return [[a,b-a,d] for a,b,d in zip(base,one,hd,strict=True)]


def jets(p,h0,h1,q,order):
    y=p['Cm']/p['g'];z=[q/h0,F(0),-(h1-h0)*q/(h0*p['Cs']*y)];coeff=determinant(p,h1)
    for n in range(order-2):
        z.append(((q if n==0 else 0)-sum(coeff[j]*z[n+j] for j in range(3)))/coeff[3])
    assert len(z)==order+1;return z


def energy_from_output(p,h,q,z):
    t=p['Cm']/p['g'];surface=[z[n]+t*z[n+1] for n in range(6)]
    core=[surface[n]+(p['Cs']*surface[n+1]+h*surface[n]+p['Cm']*z[n+1])/p['k'] for n in range(5)]
    for n in range(4):assert p['Cc']*core[n+1]+p['Cs']*surface[n+1]+p['Cm']*z[n+1]-(q if n==0 else 0)+h*surface[n]==0
    return 4


def source_energy(p,h0,h1,q):
    surface=q/h0;first=-(h1-h0)*surface/p['Cs'];core_second=p['k']*first/p['Cc'];surface_second=-(p['k']+p['g']+h1)*first/p['Cs'];sensor_second=p['g']*first/p['Cm']
    assert p['Cs']*first-q+h1*surface==0
    assert p['Cc']*core_second+p['Cs']*surface_second+p['Cm']*sensor_second+h1*first==0
    return 2


def verify(study,pin):
    p=record.checked(pin);inp=record.load(record.HERE/'inputs.json');frames=[];slots=[];energy=0;determinants=0
    for old in record.parent()['cases']:
        source=old['source_parameters'];status=old['inverse']['status'];repeated=status=='INSUFFICIENT_DISTINCT_COOLING'
        candidates=[source] if repeated else [r['parameters'] for r in old['alias_witnesses']]
        signature=sig(source);candidate_sig=[sig(c) for c in candidates];determinants+=2*(1+len(candidates))
        assert all([r[:2] for r in s]==[r[:2] for r in signature] for s in candidate_sig)
        if status=='TWO_CANDIDATES':assert len(candidates)==2 and candidate_sig[0]!=candidate_sig[1]
        if status=='CONTINUUM':assert len(candidates)==3 and all(s==signature for s in candidate_sig)
        surface_capacity=source['Cs'] if repeated else old['inverse']['invariants']['surface_capacity'];assert all(c['Cs']==surface_capacity for c in candidates)
        frames.append({'case_id':old['case_id'],'system_id':old['system_id'],'parent_inverse_status':status,'source_parameters':source,'cooling_W_K':old['cooling_W_K'],
            'candidates':candidates,'source_time_varying_signature':signature,'candidate_time_varying_signatures':candidate_sig,'surface_capacity_from_parent_inverse_J_K':surface_capacity,
            'complete_time_varying_output_alias':status=='CONTINUUM','self_only_repeated_cooling_control':repeated})
        for direction in inp['step_directions']:
            h0,h1=old['cooling_W_K'] if direction=='forward' else list(reversed(old['cooling_W_K']))
            for q in map(F,inp['constant_heat_W']):
                z0=q/h0;dy=F(0);jump=-(h1-h0)*z0*source['g']/(surface_capacity*source['Cm']);energy+=source_energy(source,h0,h1,q)
                times=[c['Cm']/c['g'] for c in candidates]
                payload={'surface_capacity_J_K':surface_capacity,'sensor_branch_time_candidates_s':times,'cooling_before_W_K':h0,'cooling_after_W_K':h1,
                    'readout_at_switch_K':z0,'first_derivative_K_s':dy,'second_derivative_jump_K_s2':jump}
                predicted=[];selected=[]
                for i,c in enumerate(candidates):
                    z=jets(c,h0,h1,q,p['maximum_output_derivative_order']);energy+=energy_from_output(c,h1,q,z)
                    predicted.append({'candidate_index':i,'output_derivatives':z,'jump_second_derivative':z[2]})
                    if -(h1-h0)*(z0+times[i]*dy)/(surface_capacity*times[i])==jump:selected.append(i)
                gap=None
                if h0==h1:kind='NO_COOLING_CHANGE'
                elif q==0:kind='ZERO_HEAT_NO_DISCRIMINATION';assert len(selected)==len(candidates)
                elif status=='CONTINUUM':
                    kind='CONTINUUM_PERSISTS';assert len(selected)==3 and all(r['output_derivatives']==predicted[0]['output_derivatives'] for r in predicted)
                else:
                    kind='TWO_CANDIDATES_DISTINGUISHED';assert len(selected)==1 and candidates[selected[0]]==source
                    gap=abs(predicted[0]['jump_second_derivative']-predicted[1]['jump_second_derivative']);assert gap>0
                slots.append({'slot_id':old['case_id']+':'+direction+':q'+str(q),'case_id':old['case_id'],'direction':direction,'heat_W':q,'cooling_before_W_K':h0,'cooling_after_W_K':h1,
                    'status':kind,'selector_features':payload,'selected_candidate_indices':selected,'candidate_predictions':predicted,'curvature_separation_K_s2':gap,
                    'equal_absolute_error_half_gap_K_s2':None if gap is None else gap/2,'source_energy_identities':2,'candidate_energy_identities':6*len(candidates),'physical_identification_claimed':False})
    counts={'source_cases':len(frames),'source_system_ids':len({f['system_id'] for f in frames}),'switch_slots':len(slots),'slot_statuses':dict(Counter(s['status'] for s in slots)),
        'candidate_views':sum(len(s['candidate_predictions']) for s in slots),'candidate_derivative_values':sum(len(c['output_derivatives']) for s in slots for c in s['candidate_predictions']),
        'source_energy_identities':sum(s['source_energy_identities'] for s in slots),'candidate_energy_identities':sum(s['candidate_energy_identities'] for s in slots),
        'time_varying_continuum_certificates':sum(f['complete_time_varying_output_alias'] for f in frames)}
    expected={'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'parent_study_sha256':inp['parent_study_sha256'],'parent_audit_sha256':inp['parent_audit_sha256'],'counts':counts,'source_cases':frames,'slots':slots,
        'readouts_are_authored_ideal_derivatives':True,'new_measurements':0,'physical_parameters_identified':False,'physical_validation':False,
        'finite_time_trajectory_enclosed':False,'physical_noise_or_actuator_bandwidth_identified':False,'full_electrothermal_motion_equivalence':False,'operating_authority':'none'}
    assert study==record.pack(expected),'complete independent scalar reconstruction'
    assert len(frames)==576 and len(slots)==2304 and counts['candidate_views']==4464 and determinants==3384 and energy==22464
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'study_sha256':record.sha(record.HERE/'results/study.json'),'counts':counts,
        'independent_state_determinants':determinants,'independently_rebuilt_candidate_derivative_values':counts['candidate_derivative_values'],'independent_energy_identities':energy,
        'primary_state_model_selector_or_study_imported':False,'shared_written_network_parent_sources_and_IO':True,'formal_proof_assistant':False,'independent_physical_validation':False}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256',required=True);p.add_argument('--audit-sha256');a=p.parse_args()
    assert record.sha(record.HERE/'results/study.json')==a.study_sha256;obj=verify(record.load(record.HERE/'results/study.json'),a.freeze_sha256);path=record.HERE/'results/audit.json'
    if a.mode=='capture':record.write(path,obj)
    elif record.sha(path)!=a.audit_sha256 or path.read_bytes()!=record.encoded(obj):raise ValueError('exact audit replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
