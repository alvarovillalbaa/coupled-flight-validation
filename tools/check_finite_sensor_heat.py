"""Real claim/role/numeric-proof corruptions and portable derived artifacts."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
import analyze_finite_sensor_heat as presentation
record=presentation.record; OWNER,STAGE,OUT=presentation.OWNER,presentation.STAGE,presentation.OUT
FREEZE,STUDY=presentation.FREEZE,presentation.STUDY
def negative(check=False):
    path=OUT/'finite-sensor-heat-negative.json'
    if check:
        r=record.load(path); record.checked(FREEZE)
        if r['status']!='PASS' or r['checker_sha256']!=record.sha(Path(__file__)) or r['study_sha256']!=STUDY or not r['positive_baseline_recomputed']: raise ValueError('negative receipt identity')
        if (r['whole_report_corruptions_refused'],r['logical_tape_corruptions_refused'],len(r['checks']))!=(8,4,12) or not all(c['rejected'] and c['structured_errors'] for c in r['checks']): raise ValueError('negative receipt coverage')
        print({'status':'PASS','negative_receipt_checks':12,'corruptions_reexecuted':False}); return
    import audit
    original=record.load(STAGE/'results/study.json'); tape=record.read_tape(original['tape']); audit.verify(original,FREEZE,STUDY)
    dc=next(i for i,g in enumerate(original['groups']) if g['profile_id']=='STEADY_STATE_LIMIT')
    changes=[('missing-stratum',lambda d:d['groups'].pop()),('source-case-drop',lambda d:d['counts'].update(source_cases=575)),
        ('global-finite-inverse-promotion',lambda d:d.update(finite_sample_global_inverse_established=True)),
        ('calibrated-noise-promotion',lambda d:d.update(physical_noise_or_heat_delivery_calibrated=True)),
        ('physical-validation-promotion',lambda d:d.update(physical_validation=True)),
        ('DC-relabelled-as-finite',lambda d:d['groups'][dc].update(profile_id='AT_10000S')),
        ('identity-controls-pooled-into-denominator',lambda d:d['groups'][0].update(pairs=1944)),
        ('wrong-temperature-unit',lambda d:d['unit_roles'].update(temperature_rise='mK'))]
    checks=[]
    for label,change in changes:
        fake=copy.deepcopy(original); change(fake)
        if fake==original: raise ValueError('no-op report corruption')
        try: audit.verify(fake,FREEZE,STUDY)
        except ValueError as e: checks.append({'case':label,'kind':'whole-report','rejected':True,'structured_errors':[{'code':'report_domain_mismatch','message':str(e)}]})
        else: raise ValueError('report corruption accepted:'+label)
    nontrivial=next(i for i,pair in enumerate(tape['pairs']) if not pair['parameters_identical'])
    logical=[('false-temperature-zero',lambda t:t['responses'][0]['temperature_boxes_K_per_W'][1].__setitem__(2,['0','0'])),
        ('candidate-pointer-replaced',lambda t:t['pairs'][nontrivial].update(candidate_response_index=t['pairs'][nontrivial]['source_response_index'])),
        ('finite-gap-erased',lambda t:t['pairs'][nontrivial]['distance_boxes_K_per_W'].__setitem__(1,['0','0'])),
        ('initial-reading-distinguished',lambda t:t['decisions'][0].__setitem__(4,1))]
    for label,change in logical:
        fake=copy.deepcopy(tape); change(fake)
        try: audit.verify(original,FREEZE,STUDY,fake)
        except ValueError as e: checks.append({'case':label,'kind':'logical-tape','rejected':True,'structured_errors':[{'code':'numeric_or_decision_proof_mismatch','message':str(e)}]})
        else: raise ValueError('logical proof corruption accepted:'+label)
    result={'status':'PASS','positive_baseline_recomputed':True,'whole_report_corruptions_refused':8,'logical_tape_corruptions_refused':4,'checks':checks,
        'checker_sha256':record.sha(Path(__file__)),'study_sha256':STUDY,'exceptions_counted':['ValueError']}
    record.write(path,result); print({'status':'PASS','whole_report_corruptions_refused':8,'logical_tape_corruptions_refused':4})
def contracts(check=False):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src')); from research_contracts import validate,verify_payloads
    p=record.checked(FREEZE); path=OUT/'finite-sensor-heat-fnd.json'; created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    parent=record.load(OUT/'dual-heating-study.artifact.json')['artifact_id']; units=p['units']; prefix='successors/finite-sensor-heat-v1/'; artifacts=[]; checks=[]
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units: found.append({'code':'finite_sensor_heat_unit_contract','path':'units'})
        return found
    for label,payload in [('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('study',prefix+'results/study.json'),
        ('audit',prefix+'results/audit.json'),('tape',prefix+'results/tape.json.gz'),('analysis','docs/results/2026/11-20/finite-sensor-heat-analysis.json'),('protocol',prefix+'protocol.json')]:
        obj={'schema_version':'0.1.0','artifact_id':'AE-06:finite-sensor-heat:1.0.0:'+label,'project_id':'AE-06','artifact_type':'FiniteSensorHeatDiscriminationEvidence',
            'producer_version':'sha256:'+FREEZE,'payload_schema':'ae06/finite-sensor-heat/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),
            'units':dict(units),'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':[prefix+'reference.md','successors/dual-heating-v1/reference.md'],'parent_artifact_ids':[parent]},'limitations':p['limits']}
        found=errors(obj)
        if found: raise ValueError(found)
        target=OUT/('finite-sensor-heat-'+label+'.artifact.json')
        if check:
            if target.read_bytes()!=record.encoded(obj): raise ValueError('FND readback:'+label)
        else: record.write(target,obj)
        artifacts.append({'path':target.name,'sha256':record.sha(target)})
        for kind in ['hash','producer','units']:
            fake=copy.deepcopy(obj)
            if kind=='hash': fake['payload_sha256']='0'*64
            elif kind=='producer': fake['producer_version']='main'
            else: fake['units']['actual_sensor_heat']='kW'
            found=errors(fake)
            if not found: raise ValueError('FND corruption accepted')
            checks.append({'id':label,'tamper':kind,'rejected':True,'structured_errors':found})
    binding=record.load(STAGE/'results/study.json')['tape']; record.read_tape(binding); transitive=[]
    for field,bad in [('gzip_bytes',binding['gzip_bytes']+1),('canonical_bytes',binding['canonical_bytes']+1),('canonical_sha256','0'*64)]:
        fake=copy.deepcopy(binding); fake[field]=bad
        try: record.read_tape(fake)
        except ValueError as e: transitive.append({'field':field,'rejected':True,'structured_errors':[{'code':'tape_binding_mismatch','message':str(e)}]})
        else: raise ValueError('false transitive tape binding accepted')
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'transitive_tape_refusals':len(transitive),'transitive_checks':transitive,'new_observation_dataset_issued':False,'FND_source_changed':False,'physical_validation':False,'physical_noise_or_heat_delivery_calibrated':False}
    if check:
        if path.read_bytes()!=record.encoded(result): raise ValueError('FND receipt readback')
    else: record.write(path,result)
    print({'status':'PASS','artifacts':len(artifacts),'structured_tamper_refusals':len(checks),'transitive_tape_refusals':len(transitive)})
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['negative','contracts']); parser.add_argument('--check',action='store_true'); a=parser.parse_args(); globals()[a.mode](a.check)
