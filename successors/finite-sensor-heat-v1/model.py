"""Complete finite sensor-heat responses and independent-point error-box decisions."""
from collections import Counter
from fractions import Fraction as Q
import numeric
import record
def transfer(p):
    Cc,Cs,Cm,k,g,h=p; x,y=Cc/k,Cm/g
    return [h,Cc+Cs+Cm+h*(x+y),Cs*(x+y)+x*Cm+y*Cc+h*x*y,Cs*x*y],[1+h/g,(Cc*(k+h+g)+k*Cs)/(k*g),Cc*Cs/(k*g)]
def distance(a,b):
    lo,hi=a[0]-b[1],a[1]-b[0]
    return [Q(0) if lo<=0<=hi else min(abs(lo),abs(hi)),max(abs(lo),abs(hi))]
def decide(lo,hi,B):
    if not 0<=lo<=hi or B<0: raise ValueError('ordered nonnegative distance and budget')
    return 1 if lo>2*B else 0 if hi<=2*B else 2
def assemble(old,cfg,p,mode,pin):
    settings={v['view_id']:v for v in old['views']}; responses=[]; index={}; views=[]; pairs=[]; decisions=[]; groups=Counter(); diagnostics=Counter()
    def register(parameters):
        if parameters in index: return index[parameters]
        i=len(responses); boxes=[numeric.response(parameters,Q(t),p['primary']['bits'],p['primary']['uniformization_degree'],Q(p['primary']['response_padding_K_per_W'])) for t in cfg['sample_times_s']]
        width=max(b-a for box in boxes for a,b in box); state='WITHIN_REGISTERED_NUMERICAL_WIDTH' if width<=Q(p['primary']['maximum_response_width_K_per_W']) else 'NUMERICAL_WIDTH_OPEN'
        responses.append({'parameters':dict(zip(record.NAMES,parameters,strict=True)),'temperature_boxes_K_per_W':boxes,'maximum_width_K_per_W':width,'numerical_width_status':state}); index[parameters]=i; diagnostics[state]+=1
        return i
    for v in old['views']:
        params=record.parameters(v['source_parameters']); P,N=transfer(params)
        if record.pack([P,N])!=[v['P'],v['N']]: raise ValueError('parent source transfer')
        views.append({'view_id':v['view_id'],'source_case_id':v['source_case_id'],'setting_role':v['setting_role'],'response_index':register(params)})
    by_view={v['view_id']:v['response_index'] for v in views}
    for a in old['aliases']:
        v=settings[a['view_id']]; base=record.parameters(v['source_parameters']); candidate=record.parameters(a['candidate_parameters']); P,N=transfer(candidate)
        if record.pack(P)!=v['P'] or record.pack(N)!=a['sensor_N'] or not a['core_P_unchanged']: raise ValueError('old alias transfer retained')
        same=candidate==base
        if same!=(a['status']=='SOURCE_NETWORK_REPLAY'): raise ValueError('parent alias/control status')
        s,c=by_view[a['view_id']],register(candidate); distances=[]
        for t in range(len(cfg['sample_times_s'])):
            distances.append([Q(0),Q(0)] if same or t==0 else distance(responses[c]['temperature_boxes_K_per_W'][t][2],responses[s]['temperature_boxes_K_per_W'][t][2]))
        dc=abs(1/candidate[5]+1/candidate[4]-1/base[5]-1/base[4]); distances.append([dc,dc])
        pairs.append({'view_id':a['view_id'],'parent_witness_index':a['parent_witness_index'],'parent_alias_status':a['status'],
            'source_response_index':s,'candidate_response_index':c,'parameters_identical':same,'distance_boxes_K_per_W':distances})
    for i,pair in enumerate(pairs):
        for ai,q in enumerate(map(Q,cfg['sensor_heat_steps_W'])):
            for pi,profile in enumerate(cfg['protocols']):
                lo=q*max(pair['distance_boxes_K_per_W'][j][0] for j in profile['distance_slots']); hi=q*max(pair['distance_boxes_K_per_W'][j][1] for j in profile['distance_slots'])
                for bi,B in enumerate(map(Q,cfg['point_error_halfwidths_K'])):
                    code=decide(lo,hi,B); decisions.append([i,ai,pi,bi,code]); groups[pair['parent_alias_status'],ai,pi,bi,code]+=1
    grouped=[]
    for status in cfg['parent_alias_statuses']:
        for ai,q in enumerate(cfg['sensor_heat_steps_W']):
            for pi,profile in enumerate(cfg['protocols']):
                for bi,B in enumerate(cfg['point_error_halfwidths_K']):
                    grouped.append({'parent_alias_status':status,'sensor_heat_W':Q(q),'profile_id':profile['id'],'error_halfwidth_K':Q(B),
                        'pairs':sum(groups[status,ai,pi,bi,c] for c in range(3)),**{name:groups[status,ai,pi,bi,c] for name,c in cfg['status_codes'].items()}})
    counts={'source_cases':576,'source_setting_roles':len(views),'unique_source_network_settings':len({v['response_index'] for v in views}),
        'old_alias_roles':len(pairs),'parent_alias_statuses':dict(Counter(v['parent_alias_status'] for v in pairs)),
        'unique_response_parameter_sets':len(responses),'temperature_scalar_intervals':12*len(responses),'finite_response_times':len(cfg['sample_times_s']),
        'decision_roles':len(decisions),'decision_statuses':{k:sum(v[4]==c for v in decisions) for k,c in cfg['status_codes'].items()},
        'complete_strata':len(grouped),'response_width_statuses':dict(diagnostics)}
    if (len(views),len(pairs),len(responses),len(decisions),len(grouped))!=(1152,1944,1328,69984,72): raise ValueError('complete cohort matrix cardinality')
    binding=record.tape({'responses':responses,'views':views,'pairs':pairs,'decisions':decisions},mode)
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'parent_study_sha256':record.PINS['results/study.json'],'parent_audit_sha256':record.PINS['results/audit.json'],
        'counts':counts,'groups':grouped,'tape':binding,'unit_roles':p['units'],'limits':p['limits'],
        'new_measurements':0,'physical_parameters_identified':False,'finite_sample_global_inverse_established':False,'physical_noise_or_heat_delivery_calibrated':False,
        'optimal_or_continuous_maximum_experiment':False,'physical_validation':False,'native_simulator_admitted':False,'full_electrothermal_motion_equivalence':False,'operating_authority':'none'}
