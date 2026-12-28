"""Exact switched-network state derivatives and a strict jump-only selector."""
from fractions import Fraction as Q

NAMES=('Cc','Cs','Cm','k','g')
FEATURES={'surface_capacity_J_K','sensor_branch_time_candidates_s','cooling_before_W_K','cooling_after_W_K','readout_at_switch_K','first_derivative_K_s','second_derivative_jump_K_s2'}


def signature(p):
    if set(p)!=set(NAMES) or any(type(p[n]) is not Q or p[n]<=0 for n in NAMES):raise ValueError('positive exact network')
    Cc,Cs,Cm,k,g=[p[n] for n in NAMES];x,y=Cc/k,Cm/g;u,v=x+y,x*y
    return [[Q(0),Q(1),x],[Cc+Cs+Cm,u,v],[Cs*u+x*Cm+y*Cc,v,Q(0)],[Cs*v,Q(0),Q(0)]]


def state_jets(p,h0,h1,q,order):
    signature(p)
    if min(h0,h1)<=0 or q<0 or order<2:raise ValueError('positive cooling,nonnegative heat,order>=2')
    Cc,Cs,Cm,k,g=[p[n] for n in NAMES]
    initial=[q*(1/h0+1/k),q/h0,q/h0]
    A=[[-k/Cc,k/Cc,Q(0)],[k/Cs,-(k+g+h1)/Cs,g/Cs],[Q(0),g/Cm,-g/Cm]]
    states=[initial];current=initial;balances=[]
    for n in range(order):
        following=[sum(a*x for a,x in zip(row,current,strict=True))+(q/Cc if n==0 and i==0 else 0) for i,row in enumerate(A)]
        residual=Cc*following[0]+Cs*following[1]+Cm*following[2]-(q if n==0 else 0)+h1*current[1]
        assert residual==0;balances.append(residual);states.append(following);current=following
    output=[v[2] for v in states];tau=Cm/g
    assert output[1]==0 and output[2]==-(h1-h0)*output[0]/(Cs*tau)
    return output,len(balances)


def select(payload):
    if set(payload)!=FEATURES:raise ValueError('jump feature whitelist')
    Cs=payload['surface_capacity_J_K'];h0,h1=payload['cooling_before_W_K'],payload['cooling_after_W_K'];y=payload['readout_at_switch_K'];dy=payload['first_derivative_K_s'];jump=payload['second_derivative_jump_K_s2'];times=payload['sensor_branch_time_candidates_s']
    if not isinstance(times,list) or not times:raise ValueError('nonempty candidate time list')
    if any(type(v) is not Q for v in [Cs,h0,h1,y,dy,jump]+times) or min([Cs,h0,h1]+times)<=0:raise ValueError('typed positive feature parameters')
    return [i for i,tau in enumerate(times) if -(h1-h0)*(y+tau*dy)/(Cs*tau)==jump]


def source_case(old):
    status=old['inverse']['status'];source=old['source_parameters']
    candidates=[w['parameters'] for w in old['alias_witnesses']] if status!='INSUFFICIENT_DISTINCT_COOLING' else [source]
    sig=signature(source);candidate_signatures=[signature(p) for p in candidates]
    assert all([r[:2] for r in s]==[r[:2] for r in sig] for s in candidate_signatures)
    equal=all(s==sig for s in candidate_signatures)
    if status=='TWO_CANDIDATES':assert not equal and len(candidates)==2
    elif status=='CONTINUUM':assert equal and len(candidates)==3
    return {'case_id':old['case_id'],'system_id':old['system_id'],'parent_inverse_status':status,'source_parameters':source,
        'cooling_W_K':old['cooling_W_K'],'candidates':candidates,'source_time_varying_signature':sig,'candidate_time_varying_signatures':candidate_signatures,
        'surface_capacity_from_parent_inverse_J_K':source['Cs'] if status=='INSUFFICIENT_DISTINCT_COOLING' else old['inverse']['invariants']['surface_capacity'],
        'complete_time_varying_output_alias':status=='CONTINUUM','self_only_repeated_cooling_control':status=='INSUFFICIENT_DISTINCT_COOLING'}


def slot(frame,direction,q,order):
    h0,h1=frame['cooling_W_K'][::1 if direction=='forward' else -1];q=Q(q)
    source,source_balances=state_jets(frame['source_parameters'],h0,h1,q,2)
    candidates=frame['candidates'];payload={'surface_capacity_J_K':frame['surface_capacity_from_parent_inverse_J_K'],'sensor_branch_time_candidates_s':[p['Cm']/p['g'] for p in candidates],
        'cooling_before_W_K':h0,'cooling_after_W_K':h1,'readout_at_switch_K':source[0],'first_derivative_K_s':source[1],'second_derivative_jump_K_s2':source[2]}
    selected=select(payload);predictions=[];candidate_balances=0
    for i,p in enumerate(candidates):
        jets,n=state_jets(p,h0,h1,q,order);candidate_balances+=n
        predictions.append({'candidate_index':i,'output_derivatives':jets,'jump_second_derivative':jets[2]})
    separation=None
    if h0==h1:status='NO_COOLING_CHANGE'
    elif q==0:status='ZERO_HEAT_NO_DISCRIMINATION';assert len(selected)==len(candidates)
    elif frame['parent_inverse_status']=='CONTINUUM':
        status='CONTINUUM_PERSISTS';assert len(selected)==3 and all(p['output_derivatives']==predictions[0]['output_derivatives'] for p in predictions)
    else:
        status='TWO_CANDIDATES_DISTINGUISHED';assert len(selected)==1 and candidates[selected[0]]==frame['source_parameters']
        separation=abs(predictions[0]['jump_second_derivative']-predictions[1]['jump_second_derivative']);assert separation>0
    return {'slot_id':frame['case_id']+':'+direction+':q'+str(q),'case_id':frame['case_id'],'direction':direction,'heat_W':q,'cooling_before_W_K':h0,'cooling_after_W_K':h1,
        'status':status,'selector_features':payload,'selected_candidate_indices':selected,'candidate_predictions':predictions,
        'curvature_separation_K_s2':separation,'equal_absolute_error_half_gap_K_s2':None if separation is None else separation/2,
        'source_energy_identities':source_balances,'candidate_energy_identities':candidate_balances,'physical_identification_claimed':False}
