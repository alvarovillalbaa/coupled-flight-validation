"""Write-once inverse capture and primary three-state numerical verification."""
import argparse
import time
import common

def capture(settings):
    import model
    rows=[];solves=0;maximum_balance=maximum_refinement=maximum_equal=0.;began=time.monotonic()
    for definition in settings['pole_triads_s_inv_exact']:
        poles=list(map(common.Q,definition['poles']));h=common.Q(settings['known_convection_W_K_exact'])
        candidates=model.candidates(poles,h);unique=[c for c in candidates if c['status']=='COMPATIBLE' and c['duplicate_of'] is None]
        runs=[]
        for candidate in unique:
            for profile in settings['probes']:
                resolutions=[]
                for step in settings['steps_s']:
                    if time.monotonic()-began>120:raise TimeoutError('120s phase budget')
                    result=model.trajectory(candidate,h,profile,step);solves+=1
                    maximum_balance=max(maximum_balance,result['balance_relative'])
                    resolutions.append({'step_s':step,**result})
                gap=max(abs(a-b) for x,y in zip(resolutions[0]['trace'],resolutions[-1]['trace'],strict=True) for a,b in zip(x[1:4],y[1:4],strict=True))
                maximum_refinement=max(maximum_refinement,gap)
                runs.append({'candidate_id':candidate['id'],'profile':profile,'resolutions':resolutions})
        for profile in settings['probes']:
            selected=[r['resolutions'][-1]['trace'] for r in runs if r['profile']==profile]
            for trace in selected[1:]:
                maximum_equal=max(maximum_equal,max(abs(a[3]-b[3]) for a,b in zip(selected[0],trace,strict=True)))
        groups={str(c['tau_s']):[v['id'] for v in unique if v['tau_s']==c['tau_s']] for c in unique}
        rows.append({'id':definition['id'],'poles_s_inv':poles,'h_W_K':h,'inverse_slots':candidates,
                     'distinct_parameter_triples':len(unique),'exact_tau_conditioned_candidates':groups,'runs':runs})
    gates=settings['gates']
    if maximum_balance>gates['balance_relative'] or maximum_refinement>gates['refinement_sample_absolute_K'] or maximum_equal>gates['same_transfer_sample_absolute_K']:
        raise AssertionError('primary numerical gate failed')
    summary={'inverse_slots':sum(len(r['inverse_slots']) for r in rows),
             'distinct_parameter_triples':sum(r['distinct_parameter_triples'] for r in rows),
             'compatible_slots':sum(c['status']=='COMPATIBLE' for r in rows for c in r['inverse_slots']),
             'negative_slots':sum(c['status']=='NO_REAL_CAPACITY' for r in rows for c in r['inverse_slots']),
             'duplicate_slots':sum(c['duplicate_of'] is not None for r in rows for c in r['inverse_slots']),
             'trajectory_solves':solves,'maximum_balance_relative':maximum_balance,
             'maximum_refinement_sample_K':maximum_refinement,'maximum_equal_transfer_fine_sample_K':maximum_equal}
    return {'version':common.VERSION,'status':'PASS','freeze_sha256':common.sha(common.HERE/'freeze.json'),'rows':rows,'summary':summary,
            'new_measurements':0,'physical_validation':False,'full_feedback_equivalence':False,'operating_authority':'none'}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('capture','replay'))
    parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256');args=parser.parse_args()
    settings=common.checked(args.freeze_sha256);target=common.HERE/'results/study.json'
    try:
        if args.mode=='replay' and common.sha(target)!=args.study_sha256:raise ValueError('external study mismatch')
        result=capture(settings)
        if args.mode=='capture':common.write(target,result)
        elif target.read_bytes()!=common.encoded(result):raise AssertionError('exact primary replay differs')
        print({'mode':args.mode,'status':'PASS','sha256':common.sha(target),'summary':result['summary']})
    except Exception as exc:
        path=common.HERE/'results'/('first-failure-'+args.mode+'.json')
        if not path.exists():common.write(path,{'status':'FAIL','mode':args.mode,'type':type(exc).__name__,'reason':str(exc),'freeze_sha256':args.freeze_sha256})
        raise

if __name__=='__main__':main()
