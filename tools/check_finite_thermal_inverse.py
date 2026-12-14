"""Pinned report integrity, real certificate corruptions and FND-01 artifacts."""
import argparse
import copy
from datetime import datetime,timezone
from pathlib import Path
import sys
import analyze_finite_thermal_inverse as presentation
record=presentation.record; OWNER,STAGE,OUT=presentation.OWNER,presentation.STAGE,presentation.OUT

def report_identity(obj,pins):
    if record.digest(obj)!=pins['results/study.json']: raise ValueError('pinned complete report identity')

def negative(check=False):
    path=OUT/'finite-thermal-inverse-negative.json'; pins,p,r,a,t=presentation.checked()
    if check:
        obj=record.load(path)
        if obj['status']!='PASS' or obj['checker_sha256']!=record.sha(Path(__file__)) or obj['scientific_pins']!=pins or (obj['report_integrity_refusals'],obj['certificate_domain_refusals'])!=(8,6) or not all(c['rejected'] and c['structured_errors'] for c in obj['checks']): raise ValueError('negative receipt identity/coverage')
        print({'status':'PASS','receipt_checks':14,'corruptions_reexecuted':False}); return
    import audit
    from fractions import Fraction as Q
    c=next(c for c in t['responses'] if c['inversions'][0]['status']=='CERTIFIED_CONDITIONAL_ENCLOSURE'); y=[tuple(map(Q,v)) for v in c['observations_K']]; v=c['inversions'][0]
    audit.certificate(y,Q(p['step_W']),Q(p['spacing_s']),Q(0),v); report_identity(r,pins)
    checks=[]
    changes=[('physical-validation-promotion',lambda x:x.update(physical_validation=True)),('native-admission-promotion',lambda x:x.update(native_admission=True)),('new-measurement-promotion',lambda x:x.update(new_measurements=1)),('noisy-point-uniqueness-promotion',lambda x:x.update(noisy_point_uniqueness_claimed=True)),('missing-inverse-stratum',lambda x:x['inverse_summary'].pop()),('parameter-card-drop',lambda x:x['counts'].update(parameter_cards=1327)),('changed-heat-unit',lambda x:x.update(actual_sensor_heat_unit='kW')),('wrong-freeze',lambda x:x.update(freeze_sha256='0'*64))]
    for label,change in changes:
        fake=copy.deepcopy(r); change(fake)
        try: report_identity(fake,pins)
        except ValueError as e: checks.append({'case':label,'kind':'pinned-report-integrity','rejected':True,'structured_errors':[{'code':'pinned_report_mismatch','message':str(e)}]})
        else: raise ValueError('report corruption accepted:'+label)
    changes=[('erased-hankel',lambda x:x.update(hankel_determinant=['0','0'])),('wrong-annihilator',lambda x:x['coefficients'].__setitem__(0,['0','0'])),('root-outside-unit-interval',lambda x:x['roots'].__setitem__(0,['-1','0'])),('zero-weight',lambda x:x['weights'].__setitem__(0,['0','0'])),('wrong-logarithmic-rate',lambda x:x['rates'].__setitem__(0,['1','1'])),('erased-heat-capacity',lambda x:x['parameters'].update(Cc=['0','0']))]
    for label,change in changes:
        fake=copy.deepcopy(v); change(fake)
        try: audit.certificate(y,Q(p['step_W']),Q(p['spacing_s']),Q(0),fake)
        except ValueError as e: checks.append({'case':label,'kind':'certificate-domain','rejected':True,'structured_errors':[{'code':'inverse_certificate_mismatch','message':str(e)}]})
        else: raise ValueError('certificate corruption accepted:'+label)
    obj={'status':'PASS','scientific_pins':pins,'checker_sha256':record.sha(Path(__file__)),'report_integrity_refusals':8,'certificate_domain_refusals':6,'positive_certificate_recomputed':True,'whole_matrix_not_recomputed_for_each_corruption':True,'checks':checks}
    record.write(path,obj); print({'status':'PASS','report_integrity_refusals':8,'certificate_domain_refusals':6})

def contracts(check=False):
    pins,p,r,a,t=presentation.checked(); sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate,verify_payloads
    path=OUT/'finite-thermal-inverse-fnd.json'; created=record.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    units={'temperature_rise':'K','actual_sensor_heat':'W','time':'s','capacity':'J/K','conductance':'W/K','matrix_rate':'1/s'}
    parent=record.load(OWNER/'docs/results/2026/11-20/finite-sensor-heat-study.artifact.json')['artifact_id']; artifacts=[]; checks=[]; prefix='successors/finite-thermal-inverse-v1/'
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units: found.append({'code':'finite_inverse_unit_contract','path':'units'})
        return found
    for label,payload in [('freeze',prefix+'freeze.json'),('source-binding',prefix+'source-binding.json'),('protocol',prefix+'protocol.json'),('study',prefix+'results/study.json'),('audit',prefix+'results/audit.json'),('tape',prefix+'results/tape.json.gz'),('analysis','docs/results/2026/11-21/finite-thermal-inverse-analysis.json')]:
        obj={'schema_version':'0.1.0','artifact_id':'AE-06:finite-thermal-inverse:1.0.0:'+label,'project_id':'AE-06','artifact_type':'FiniteThermalInverseEvidence','producer_version':'sha256:'+pins['freeze.json'],'payload_schema':'ae06/finite-thermal-inverse/'+label+'/1.0.0','payload_path':payload,'payload_sha256':record.sha(OWNER/payload),'units':units,'evidence_class':'derived','provenance':{'created_at':created,'producer_revision':'sha256:'+pins['freeze.json'],'source_refs':[prefix+'reference.md','successors/finite-sensor-heat-v1/reference.md'],'parent_artifact_ids':[parent]},'limitations':p['limits']}
        if errors(obj): raise ValueError(errors(obj))
        target=OUT/('finite-thermal-inverse-'+label+'.artifact.json')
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
            if not found: raise ValueError('FND corruption accepted:'+kind)
            checks.append({'id':label,'tamper':kind,'rejected':True,'structured_errors':found})
    transitive=[]
    for key,bad in [('gzip_bytes',r['tape']['gzip_bytes']+1),('canonical_bytes',r['tape']['canonical_bytes']+1),('canonical_sha256','0'*64)]:
        fake=copy.deepcopy(r['tape']); fake[key]=bad
        try: record.read_tape(fake)
        except ValueError as e: transitive.append({'field':key,'rejected':True,'structured_errors':[{'code':'tape_binding_mismatch','message':str(e)}]})
        else: raise ValueError('false tape binding accepted')
    result={'status':'PASS','created_at':created,'scientific_pins':pins,'artifacts':artifacts,'tamper_refusals':len(checks),'checks':checks,'transitive_tape_refusals':len(transitive),'transitive_checks':transitive,'new_observation_dataset_issued':False,'physical_validation':False}
    if check:
        if path.read_bytes()!=record.encoded(result): raise ValueError('FND receipt readback')
    else: record.write(path,result)
    print({'status':'PASS','artifacts':len(artifacts),'tamper_refusals':len(checks),'transitive_tape_refusals':len(transitive)})

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('mode',choices=['negative','contracts']); parser.add_argument('--check',action='store_true'); x=parser.parse_args(); globals()[x.mode](x.check)
