"""Actual full-report refusals and derived two-input unit-bound interchange."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from pathlib import Path
import sys
from analyze_dual_heating import record,OWNER,STAGE,OUT,FREEZE,STUDY,AUDIT,accepted
import audit as domain


def negative(check):
    _,base,_=accepted(); domain.verify(base,FREEZE,STUDY)
    mutations=[
        ('drop_setting_role',lambda r:r['views'].pop()),
        ('false_recovered_capacity',lambda r:r['views'][0]['inverse']['parameters'].update(Cm='1')),
        ('alter_sensor_transfer',lambda r:r['views'][0]['N'].__setitem__(0,'1')),
        ('alter_old_core_transfer',lambda r:r['views'][0]['P'].__setitem__(0,'1')),
        ('feed_source_truth_to_inverse',lambda r:r['views'][0].update(source_total_or_parameters_passed_to_inverse=True)),
        ('invent_independent_cooling_input',lambda r:r['views'][0].update(independent_cooling_passed_to_inverse=True)),
        ('erase_added_sensor_energy_input',lambda r:r['views'][0]['energy_identities'].update(input_coefficients=['1','0'])),
        ('claim_old_alias_still_jointly_identical',lambda r:r['aliases'][0].update(status='SOURCE_NETWORK_REPLAY')),
        ('erase_continuum_monotonicity',lambda r:r['continuum_certificates'][0].update(derivative='0')),
        ('hide_unknown_heat_gain',lambda r:r['unknown_gain_scale_views'][0].update(actual_heat_per_nominal_command_gain='1')),
        ('misstate_independent_thermal_reference',lambda r:r['unknown_gain_scale_views'][0].update(independent_absolute_cooling_or_thermal_scale_supplied=True)),
        ('claim_physical_identification',lambda r:r.update(physical_parameters_identified=True))]
    checks=[]
    for name,mutate in mutations:
        fake=deepcopy(base); mutate(fake)
        try: domain.verify(fake,FREEZE,STUDY)
        except ValueError as exc: checks.append({'case':name,'rejected':True,'structured_errors':[{'code':'dual_heating_domain_refused','reason':str(exc)}]})
        else: raise ValueError('forged complete report accepted:'+name)
    result={'status':'PASS','positive_baseline_recomputed':True,'study_sha256':STUDY,'accepted_audit_sha256':AUDIT,
        'complete_report_corruptions_refused':len(checks),'checks':checks,'checker_sha256':record.sha(Path(__file__)),
        'scope':'Actual inverse/source/coefficient/calibration/scale report domain;in-memory mutations only,no on-disk scientific edits.'}
    path=OUT/'dual-heating-negative.json'
    if check: assert path.read_bytes()==record.encoded(result)
    else: record.exclusive(path,result)
    print({'status':'PASS','domain_refusals':len(checks)})


def contracts(check):
    sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate,verify_payloads
    protocol,_,_=accepted(); target=OUT/'dual-heating-fnd.json'
    created=record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json',
        'audit':STAGE/'results/audit.json','analysis':OUT/'dual-heating-analysis.json',
        'settings':OUT/'dual-heating-settings.csv','scales':OUT/'dual-heating-scales.csv'}
    units=dict(protocol['unit_roles'])
    def errors(obj):
        found=validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        if obj['units']!=units: found.append({'code':'dual_heating_units_differ'})
        return found
    artifacts=[]; checks=[]
    for name,path in payloads.items():
        obj={'schema_version':'0.1.0','artifact_id':'AE-06:dual-heating:1.0.0:'+name,'project_id':'AE-06',
            'artifact_type':'ConditionalCalibratedTwoHeatInputIdentifiability','producer_version':'sha256:'+FREEZE,
            'payload_schema':'ae06/dual-heating/'+name+'/1.0.0','payload_path':str(path.relative_to(OWNER)),
            'payload_sha256':record.sha(path),'units':dict(units),'evidence_class':'derived',
            'provenance':{'created_at':created,'producer_revision':'sha256:'+FREEZE,
                'source_refs':['urn:sha256:'+record.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
            'limitations':[
                'Same576authored source cases/144networks;1152setting roles contain576unique network/setting cards. Duplicate roles and reused networks are not new specimens,independent observations or a physical holdout.',
                'New calibrated core/sensor heat-input topology at the same fixed cooling/network;exact full absolute transfers yield one positive-model solution for each role. Inverse receives only P,N,no source parameters,total capacity or independent cooling.',
                'All1944parent witness views retained:1224different networks are distinguished by sensor heat,720replay source networks.216whole-open-continuum certificates use a written strict-monotonicity proof,not finite witnesses alone.',
                'Without an independently supplied absolute cooling/thermal scale,unknown common heat-command gain permits a positive scaling family.2304registered scale views preserve full command transfers;they are not physical uncertainty intervals. Independent known h would exclude this scaling family.',
                'Primary and audit share source,written network and Fraction library.19656state/cofactor determinants,8064transfer coefficients and5760stored-energy equalities are exact arithmetic checks,not formal proof or physical validation.',
                'No finite-time,finite-bandwidth,noise-tolerant estimator,instrument specification,physical parameter calibration or full electrothermal/motion equivalence.',
                'Actual heat delivery/node placement,output gain,clock,initial state,constant thermal properties and extra lead/electronic modes require independent experimental support.',
                'All earlier twins,continua,repeated-cooling labels,finite-ramp noise conclusions,native failed/indeterminate claims and frozen outcomes remain unchanged. No acquisition,installation,hardware,publication,operating authority or recovered-laptop merge;source export/fresh installation storage-gated.']}
        found=errors(obj)
        if found: raise ValueError(found)
        artifact=OUT/('dual-heating-'+name+'.artifact.json')
        if check: assert artifact.read_bytes()==record.encoded(obj)
        else: record.exclusive(artifact,obj)
        artifacts.append({'path':artifact.name,'sha256':record.sha(artifact)})
        for kind in ['payload','producer','units']:
            fake=deepcopy(obj)
            if kind=='payload': fake['payload_sha256']='0'*64
            elif kind=='producer': fake['producer_version']='main'
            else: fake['units']['actual_heat_input']='K'
            found=errors(fake)
            if not found: raise ValueError('FND tamper accepted')
            checks.append({'artifact':name,'tamper':kind,'rejected':True,'structured_errors':found})
    result={'status':'PASS','created_at':created,'artifacts':artifacts,'structured_tamper_refusals':len(checks),'checks':checks,
        'new_dataset_issued':False,'physical_validation':False,'FND_source_changed':False}
    if check: assert target.read_bytes()==record.encoded(result)
    else: record.exclusive(target,result)
    print({'status':'PASS','FND_artifacts':len(artifacts),'tamper_refusals':len(checks)})


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('mode',choices=['negative','contracts']); p.add_argument('--check',action='store_true'); a=p.parse_args()
    globals()[a.mode](a.check)
