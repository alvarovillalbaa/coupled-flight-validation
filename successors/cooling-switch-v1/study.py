"""Full source-preserving cooling-switch design matrix and exact replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import record
import model


def run(p,inp,pin):
    began=time.monotonic();frames=[];slots=[]
    for old in record.parent()['cases']:
        frame=model.source_case(old);frames.append(frame)
        for direction in inp['step_directions']:
            for q in map(Q,inp['constant_heat_W']):slots.append(model.slot(frame,direction,q,p['maximum_output_derivative_order']))
        if time.monotonic()-began>p['phase_wall_seconds']:raise ValueError('phase wall cap')
    counts={'source_cases':len(frames),'source_system_ids':len({f['system_id'] for f in frames}),'switch_slots':len(slots),
        'slot_statuses':dict(Counter(s['status'] for s in slots)),'candidate_views':sum(len(s['candidate_predictions']) for s in slots),
        'candidate_derivative_values':sum(len(c['output_derivatives']) for s in slots for c in s['candidate_predictions']),
        'source_energy_identities':sum(s['source_energy_identities'] for s in slots),'candidate_energy_identities':sum(s['candidate_energy_identities'] for s in slots),
        'time_varying_continuum_certificates':sum(f['complete_time_varying_output_alias'] for f in frames)}
    assert len(frames)==p['source_cases'] and counts['source_system_ids']==p['source_system_ids'] and len(slots)==p['switch_slots'] and counts['candidate_views']==p['candidate_views']
    return {'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'source_binding_sha256':record.sha(record.HERE/'source-binding.json'),
        'parent_study_sha256':inp['parent_study_sha256'],'parent_audit_sha256':inp['parent_audit_sha256'],'counts':counts,'source_cases':frames,'slots':slots,
        'readouts_are_authored_ideal_derivatives':True,'new_measurements':0,'physical_parameters_identified':False,'physical_validation':False,
        'finite_time_trajectory_enclosed':False,'physical_noise_or_actuator_bandwidth_identified':False,'full_electrothermal_motion_equivalence':False,'operating_authority':'none'}


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['capture','replay']);p.add_argument('--freeze-sha256',required=True);p.add_argument('--study-sha256');a=p.parse_args()
    protocol=record.checked(a.freeze_sha256);path=record.HERE/'results/study.json'
    if a.mode=='capture' and path.exists():raise ValueError('preserve first capture')
    if a.mode=='replay' and record.sha(path)!=a.study_sha256:raise ValueError('external study pin')
    obj=run(protocol,record.load(record.HERE/'inputs.json'),a.freeze_sha256)
    if a.mode=='capture':record.write(path,obj)
    elif path.read_bytes()!=record.encoded(obj):raise ValueError('exact study replay')
    print({'status':'PASS','mode':a.mode,'sha256':record.sha(path),'counts':obj['counts']})
