"""Read exact inverse dispositions and descriptive numerical examples."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/sensor-lag-identifiability-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import common
PINS={'freeze.json':'82099a516a7a664d9e92373da534c53becbb35dff5c45ddf0868ddb86b940dcc',
      'results/study.json':'9965a7b5743ab89b65501ec9d3216424966c7e58deed1ec99f06110c08f201c5',
      'results/audit.json':'a3a6fb48f16af34ca8631aa7297df34ad464fe381d65656165be61aad0b17dd0'}

def analyze():
    for name,h in PINS.items():assert common.sha(STAGE/name)==h,name
    common.checked(PINS['freeze.json']);report=common.load(STAGE/'results/study.json');audit=common.load(STAGE/'results/audit.json')
    assert report['status']==audit['status']=='PASS' and audit['study_sha256']==PINS['results/study.json']
    rows=[];example=[]
    for case in report['rows']:
        for candidate in case['inverse_slots']:
            r={'case':case['id'],'candidate':candidate['id'],'status':candidate['status'],'duplicate_of':candidate['duplicate_of'],
               'tau_s_exact':candidate['tau_s'],'discriminant_exact':candidate['discriminant_s_inv2']}
            cert=candidate.get('certificate')
            for k,field in [('capacity_J_K','capacity_interval_J_K'),('conductance_W_K','conductance_interval_W_K')]:
                r[k+'_lower_exact']=None if cert is None else cert[field][0]
                r[k+'_upper_exact']=None if cert is None else cert[field][1]
                r[k+'_rounded6']=None if cert is None else format(float(sum(cert[field])/2),'.6f')
            rows.append(r)
            if case['id']=='separated' and candidate['status']=='COMPATIBLE' and candidate['duplicate_of'] is None:
                run=next(v for v in case['runs'] if v['candidate_id']==candidate['id'] and v['profile']=='step')
                last=run['resolutions'][-1]['trace'][-1]
                example.append({'candidate':candidate['id'],'tau_s':int(candidate['tau_s']),
                    'capacity_J_K_rounded6':r['capacity_J_K_rounded6'],'conductance_W_K_rounded6':r['conductance_W_K_rounded6'],
                    'core_rise_K_rounded6':format(last[1],'.6f'),'surface_rise_K_rounded6':format(last[2],'.6f'),
                    'readout_rise_K_rounded6':format(last[3],'.6f')})
    payloads={}
    for name,data in [('sensor-lag-candidates.csv',rows),('sensor-lag-step-example.csv',example)]:
        stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=list(data[0]),lineterminator='\n');writer.writeheader();writer.writerows(data)
        payloads[name]=stream.getvalue().encode()
    result={'version':common.VERSION,'status':'PASS','pins':PINS,'summary':report['summary'],'audit':audit,
            'step_example':example,'CSV':{n:{'sha256':hashlib.sha256(raw).hexdigest(),'rows':18 if 'candidates' in n else 6} for n,raw in payloads.items()},
            'rounded_values_are_descriptive_not_metrology_intervals':True,'new_measurements':0,'physical_validation':False,
            'new_untouched_holdout':False,'full_coupled_equivalence':False,'operating_authority':'none'}
    return result,rows,example,payloads

def main(check):
    result,_,_,payloads=analyze();payloads['sensor-lag-analysis.json']=common.encoded(result)
    for name,raw in payloads.items():
        path=OUT/name
        if check:assert path.read_bytes()==raw,name
        else:
            with path.open('xb') as stream:stream.write(raw)
    print({'status':'PASS','candidate_rows':18,'example_rows':6,'distinct_triples':[c['distinct_parameter_triples'] for c in result['audit']['cases']]})

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');main(parser.parse_args().check)
