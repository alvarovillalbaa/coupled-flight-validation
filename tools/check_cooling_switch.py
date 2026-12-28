"""Whole-report corruption controls and unit-bound FND artifacts."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/cooling-switch-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));sys.path.insert(0,str(OWNER.parent/'research-contracts/src'));import record;import audit
FREEZE='af8a2487008d817f166fc7da15337ebfd4e6868eee3cc0fbd717081cde84255a'


def negative(check=False):
    original=record.load(STAGE/'results/study.json');audit.verify(original,FREEZE)
    mutations=[('missing-source-case',lambda d:d['source_cases'].pop()),('missing-switch-slot',lambda d:d['slots'].pop()),
        ('missing-candidate',lambda d:next(r for r in d['slots'] if r['status']=='TWO_CANDIDATES_DISTINGUISHED')['candidate_predictions'].pop()),
        ('private-source-feature',lambda d:d['slots'][0]['selector_features'].update(source_parameters='injected')),
        ('future-derivative-feature',lambda d:d['slots'][0]['selector_features'].update(future_derivative6='injected')),
        ('curvature-jump-erasure',lambda d:next(r for r in d['slots'] if r['status']=='TWO_CANDIDATES_DISTINGUISHED')['selector_features'].update(second_derivative_jump_K_s2='0')),
        ('wrong-candidate-selection',lambda d:next(r for r in d['slots'] if r['status']=='TWO_CANDIDATES_DISTINGUISHED').update(selected_candidate_indices=[])),
        ('false-continuum-identification',lambda d:next(r for r in d['slots'] if r['status']=='CONTINUUM_PERSISTS').update(status='TWO_CANDIDATES_DISTINGUISHED')),
        ('zero-heat-promotion',lambda d:next(r for r in d['slots'] if r['status']=='ZERO_HEAT_NO_DISCRIMINATION').update(status='TWO_CANDIDATES_DISTINGUISHED')),
        ('no-step-control-dropped',lambda d:d['slots'].remove(next(r for r in d['slots'] if r['status']=='NO_COOLING_CHANGE'))),
        ('energy-accounting-erasure',lambda d:d['slots'][0].update(candidate_energy_identities=0)),('physical-promotion',lambda d:d.update(physical_parameters_identified=True))]
    checks=[]
    for label,mutate in mutations:
        fake=copy.deepcopy(original);mutate(fake)
        try:audit.verify(fake,FREEZE)
        except (AssertionError,ValueError,KeyError) as e:checks.append({'case':label,'rejected':True,'exception_type':type(e).__name__})
        else:raise AssertionError('forgery accepted:'+label)
    result={'status':'PASS','complete_report_corruptions_refused':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),'study_sha256':record.sha(STAGE/'results/study.json')}
    path=OUT/'cooling-switch-negative-reports.json'
    if check:assert path.read_bytes()==record.encoded(result)
    else:record.write(path,result)
    print({'status':'PASS','complete_report_corruptions_refused':len(checks)})


def contracts(check=False):
    from research_contracts import validate,verify_payloads
    record.checked(FREEZE);receipt=OUT/'cooling-switch-fnd.json';created=record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    prefix='successors/cooling-switch-v1/';specs=[('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('analysis','docs/results/2026/11-19/cooling-switch-analysis.json')]
    units={'capacity':'J/K','conductance':'W/K','branch_time':'s','heat':'W','temperature_rise':'K','cooling_rate':'W/(K*s)','curvature':'K/s^2','derivative_order':'1'}
    units.update({f'output_derivative_{n}':'K' if n==0 else f'K/s^{n}' for n in range(7)})
    checks=[];artifacts=[]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units:found+=[{'code':'cooling_switch_derivative_units','path':'units'}]
        return found
    for label,payload in specs:
        obj={'schema_version':'0.1.0','artifact_id':'AE-06:cooling-switch:1.0.0:'+label,'project_id':'AE-06','artifact_type':'ThermalCoolingInterventionEvidence',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae06/cooling-switch/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':units,'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,'source_refs':['urn:sha256:'+FREEZE],'parent_artifact_ids':[]},
            'limitations':['All576parent cases are exposed authored networks. New ideal known cooling steps and zero/one-watt steady preconditions generate exact output derivatives,not measurements or physical sensor calibration.',
                'Unequal-time endpoint twins are distinguishable by ideal curvature jumps;equal-time open continua preserve the full prescribed-heat output equation for known variable cooling and matched initialization. Three witnesses do not exhaust those continua.',
                'Positive capacities/conductances,known cooling,unit readout gain and prescribed heat are assumed. No finite actuator response,derivative noise,physical uncertainty or finite-time trajectory enclosure is supplied. Half-gap is a mathematical separation radius only.',
                'Known surface capacity is taken from the prior exact constant-transfer inverse in admitted cases;source truth and future jets are excluded from the jump selector. Repeated-cooling self controls are not inverse identification.',
                'No native electrothermal/motion feedback equivalence,flight control,hardware,physical validation or operating authority. Parent aliases and all first outcomes remain unchanged;FND identity checks do not establish applicability.']}
        assert not errors(obj),errors(obj);path=OUT/('cooling-switch-'+label+'.artifact.json')
        if check:assert path.read_bytes()==record.encoded(obj)
        else:record.write(path,obj)
        artifacts.append({'path':path.name,'sha256':record.sha(path)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash':fake['payload_sha256']='0'*64
            elif kind=='producer':fake['producer_version']='main'
            else:fake['units']['curvature']='K/s'
            found=errors(fake);assert found;checks.append({'artifact':label,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'new_observation_dataset_claimed':False,'physical_validation':False,'physical_noise_or_actuator_bandwidth_identified':False,'FND_source_changed':False}
    if check:assert receipt.read_bytes()==record.encoded(result)
    else:record.write(receipt,result)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks)})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['negative','contracts']);p.add_argument('--check',action='store_true');a=p.parse_args();globals()[a.mode](a.check)
