"""All source cases/settings, retained aliases and unknown-gain scale controls."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import record
import model


def execute(pin,protocol):
    parent=record.source(protocol); views=[]; aliases=[]; scales=[]; continua=[]
    for source in parent['cases']:
        old=source['source_parameters']; base_status=source['inverse']['status']
        for setting,(h,source_P) in enumerate(zip(source['cooling_W_K'],source['transfer_denominators'],strict=True)):
            parameters={**old,'h':h}; P,N=model.forward(parameters)
            if P!=source_P: raise ValueError('old core-input transfer changed')
            recovered=model.inverse(P,N)
            if recovered['status']!='EXACT_MODEL_UNIQUE' or recovered['parameters']!=parameters: raise ValueError('blind exact inverse differs from source')
            vid=source['case_id']+':setting'+str(setting)
            views.append({'view_id':vid,'source_case_id':source['case_id'],'setting_role':setting,
                'parent_inverse_status':base_status,'source_parameters':parameters,'P':P,'N':N,'inverse':recovered,
                'energy_identities':model.energy_identities(parameters),'source_total_or_parameters_passed_to_inverse':False,
                'independent_cooling_passed_to_inverse':False,'input_heat_and_readout_gain_assumed_calibrated':True})
            for j,witness in enumerate(source['alias_witnesses']):
                candidate={**witness['parameters'],'h':h}; AP,AN=model.forward(candidate)
                if AP!=P: raise ValueError('old alias core transfer no longer matches')
                same=candidate==parameters; indices=[i for i,(a,b) in enumerate(zip(N,AN,strict=True)) if a!=b]
                if (same and indices) or (not same and not indices): raise ValueError('joint-transfer uniqueness contradicted')
                aliases.append({'view_id':vid,'parent_witness_index':j,'candidate_parameters':candidate,'sensor_N':AN,
                    'core_P_unchanged':True,'different_sensor_numerator_indices':indices,
                    'status':'SOURCE_NETWORK_REPLAY' if same else 'DISTINGUISHED_BY_SENSOR_HEAT'})
            family=source['inverse']['continuum']
            if family is not None:
                continua.append({'view_id':vid,'endpoint_capacity_sum':family['endpoint_capacity_sum'],
                    'common_branch_time':family['time'],'h':h,'open_core_capacity_interval':[Q(0),family['endpoint_capacity_sum']],
                    'sensor_N0':'1+h*t/(S-c)','derivative':'h*t/(S-c)^2>0',
                    'whole_open_family_distinguished':True,'physical_parameter_range':False})
            for alpha in map(Q,protocol['unknown_common_heat_gain_scales']):
                altered={n:alpha*v for n,v in parameters.items()}; SP,SN=model.forward(altered)
                if [v/alpha for v in SP]!=P or SN!=N: raise ValueError('unknown common heat gain scale invariance differs')
                scales.append({'view_id':vid,'scale':alpha,'physical_network_parameters':altered,
                    'actual_heat_per_nominal_command_gain':alpha,'thermal_P':SP,'thermal_N':SN,
                    'effective_command_P':[v/alpha for v in SP],'effective_command_N':SN,
                    'independent_absolute_cooling_or_thermal_scale_supplied':False,
                    'status':'DISTINCT_NETWORK_IDENTICAL_COMMAND_TRANSFERS'})
    counts={'source_cases':len(parent['cases']),'setting_views':len(views),
        'unique_network_and_setting_cards':len({tuple(v['source_parameters'][n] for n in model.NAMES) for v in views}),
        'parent_statuses':dict(Counter(c['inverse']['status'] for c in parent['cases'])),
        'new_inverse_statuses':dict(Counter(v['inverse']['status'] for v in views)),
        'parent_alias_views':len(aliases),'alias_statuses':dict(Counter(v['status'] for v in aliases)),
        'continuum_setting_certificates':len(continua),'unknown_heat_gain_scale_views':len(scales),
        'transfer_coefficients':7*len(views),'stored_energy_equalities':5*len(views)}
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,
        'parent_report_sha256':record.sha(record.OWNER/protocol['parent_report']),
        'views':views,'aliases':aliases,'continuum_certificates':continua,'unknown_gain_scale_views':scales,
        'counts':counts,'proof':protocol['proof'],'unit_roles':protocol['unit_roles'],'limits':protocol['limits'],
        'new_measurements':0,'physical_parameters_identified':False,'physical_validation':False,
        'finite_noisy_experiment_identifiability_established':False,'full_electrothermal_motion_equivalence':False,
        'operating_authority':'none'}


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['capture','replay']); p.add_argument('--freeze-sha256',required=True); p.add_argument('--study-sha256'); a=p.parse_args()
    protocol=record.checked(a.freeze_sha256)
    if a.mode=='capture': record.exclusive(record.HERE/'results/first-study-attempt.json',{'freeze_sha256':a.freeze_sha256,'preserve_on_failure':True})
    result=execute(a.freeze_sha256,protocol); path=record.HERE/'results/study.json'
    if a.mode=='capture': record.exclusive(path,result)
    elif record.sha(path)!=a.study_sha256 or path.read_bytes()!=record.encoded(result): raise ValueError('exact first-study replay differs')
    print(json.dumps({'status':'PASS','sha256':record.sha(path),'counts':result['counts']},sort_keys=True))
