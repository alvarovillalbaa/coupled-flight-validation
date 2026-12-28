"""Separate complete-report corruption controls and FND-01 envelopes."""
import argparse
from copy import deepcopy
from datetime import datetime,timezone
from decimal import localcontext
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/sensor-lag-identifiability-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import common
FREEZE='82099a516a7a664d9e92373da534c53becbb35dff5c45ddf0868ddb86b940dcc'

def negative_reports(check):
    import audit
    audit.independent_process();settings=common.checked(FREEZE);original=common.load(STAGE/'results/study.json')
    controls=[]
    for name in ('wrong_tau','conductance','fake_sqrt','omitted_slot','negative_parameters','duplicate','readout','core','input_energy','ledger','omitted_run','summary'):
        altered=deepcopy(original)
        first=altered['rows'][0];slot=first['inverse_slots'][0];fine=first['runs'][0]['resolutions'][-1]
        if name=='wrong_tau':slot['tau_s']+=1
        elif name=='conductance':slot['parameters']['conductance_W_K']['rational']+=1
        elif name=='fake_sqrt':slot['certificate']['sqrt_interval']=[common.Q(0),common.Q(0)]
        elif name=='omitted_slot':first['inverse_slots'].pop()
        elif name=='negative_parameters':altered['rows'][1]['inverse_slots'][-1]['parameters']={}
        elif name=='duplicate':altered['rows'][2]['inverse_slots'][2]['duplicate_of']=None
        elif name=='readout':fine['trace'][-1][3]+=.01
        elif name=='core':fine['trace'][-1][1]+=.01
        elif name=='input_energy':fine['input_J']+=10
        elif name=='ledger':fine['rejected_J']+=10
        elif name=='omitted_run':first['runs'].pop()
        elif name=='summary':altered['summary']['maximum_equal_transfer_fine_sample_K']=1
        try:
            with localcontext(audit.CONTEXT):audit.inspect(settings,altered)
        except (ValueError,AssertionError) as exc:
            controls.append({'control':name,'rejected':True,'error_type':type(exc).__name__,'reason':str(exc)});continue
        raise AssertionError('forged complete report accepted: '+name)
    audit.independent_process()
    result={'status':'PASS','complete_report_tamper_rejections':len(controls),'checks':controls,
            'control_source_sha256':common.sha(Path(__file__)),'primary_modules_imported':False}
    target=OUT/'sensor-lag-negative-reports.json'
    if check:assert target.read_bytes()==common.encoded(result)
    else:common.write(target,result)
    print({'status':'PASS','complete_report_tamper_rejections':len(controls)})

def contracts(check):
    common.checked(FREEZE);sys.path.insert(0,str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate
    payloads={'freeze':STAGE/'freeze.json','source-binding':STAGE/'source-binding.json','study':STAGE/'results/study.json',
              'audit':STAGE/'results/audit.json','analysis':OUT/'sensor-lag-analysis.json'}
    refused=[]
    for name,path in payloads.items():
        target=OUT/('sensor-lag-'+name+'.artifact.json')
        if check:record=common.load(target)
        else:
            record={'schema_version':'0.1.0','artifact_id':'AE-06:sensor-lag:1.0.0:'+name,'project_id':'AE-06',
                    'artifact_type':'SensorLag'+name.title().replace('-',''),'producer_version':common.VERSION,
                    'payload_path':str(path.relative_to(OWNER)),'payload_sha256':common.sha(path),'payload_schema':'ae06/sensor-lag-'+name+'/1.0.0',
                    'evidence_class':'derived','units':{'capacity':'J/K','conductance':'W/K','temperature':'K','time':'s'},
                    'provenance':{'created_at':datetime.now(timezone.utc).isoformat(),'producer_revision':'sha256:'+FREEZE,
                                  'source_refs':['urn:sha256:'+common.sha(STAGE/'source-binding.json')],'parent_artifact_ids':[]},
                    'limitations':['Three authored transfer functions with prescribed heat,known convection,fixed60/40split and a nonloading first-order readout;no observations or parameter fit.',
                                   'Exact inverse identities and separate analytic numerical checks qualify only this stated model,not complete electrothermal/motion feedback.',
                                   'Real sensor loading,uncertain heat,initial states,multiple lags and variable conditions change identifiability.',
                                   'No physical sensor calibration,untouched holdout,aircraft qualification or operating authority.',
                                   'FND checks metadata and raw integrity only;not scientific validity or source authenticity. Source export and fresh install remain separate storage-gated checks.']}
            errors=validate(record,'artifact',root=OWNER)
            if errors:raise AssertionError(errors)
            common.write(target,record)
        errors=validate(record,'artifact',root=OWNER)
        if errors:raise AssertionError(errors)
        assert record['payload_sha256']==common.sha(path) and record['producer_version']==common.VERSION
        for field,value in [('payload_sha256','0'*64),('payload_path','../escape.json'),('producer_version','main')]:
            changed=deepcopy(record);changed[field]=value;errors=validate(changed,'artifact',root=OWNER);assert errors
            refused.append({'artifact':name,'field':field,'codes':sorted({e['code'] for e in errors})})
    result={'status':'PASS','envelopes':5,'tamper_rejections':len(refused),'checks':refused,'physical_validation':False,'fresh_installation':False}
    target=OUT/'sensor-lag-fnd.json'
    if check:assert target.read_bytes()==common.encoded(result)
    else:common.write(target,result)
    print({'status':'PASS','envelopes':5,'tamper_rejections':len(refused)})

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('negative','contracts'));parser.add_argument('--check',action='store_true');args=parser.parse_args()
    (negative_reports if args.mode=='negative' else contracts)(args.check)
