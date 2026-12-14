"""Complete finite inverse presentation, with immutable externally pinned readback."""
import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1]; STAGE=OWNER/'successors/finite-thermal-inverse-v1'; OUT=OWNER/'docs/results/2026/11-21'
sys.path.insert(0,str(STAGE)); import record

def checked():
    pins=record.load(OUT/'finite-thermal-inverse-pins.json')
    for n,h in pins.items():
        if record.sha(STAGE/n)!=h: raise ValueError('scientific identity:'+n)
    p=record.checked(pins['freeze.json']); r=record.load(STAGE/'results/study.json'); a=record.load(STAGE/'results/audit.json')
    if r['status']!=a['status'] or r['status']!='PASS' or a['study_sha256']!=pins['results/study.json'] or a['summary']!=r['inverse_summary']: raise ValueError('accepted study/audit identity')
    return pins,p,r,a,record.read_tape(r['tape'])

def csv_bytes(rows):
    columns=list(dict.fromkeys(k for r in rows for k in r)); stream=io.StringIO(newline=''); w=csv.DictWriter(stream,columns,lineterminator='\n'); w.writeheader(); w.writerows(rows)
    return stream.getvalue().encode()

def compressed(raw):
    stream=io.BytesIO()
    with gzip.GzipFile(filename='',fileobj=stream,mode='wb',mtime=0) as f: f.write(raw)
    return stream.getvalue()

def analyze():
    pins,p,r,a,t=checked(); observations=[]; inversions=[]; parameters=[]; pairs=[]
    for c in t['responses']:
        i=c['parameter_index']
        for time,y in zip(p['sample_times_s'],c['observations_K'],strict=True): observations.append(dict(parameter_index=i,time_s=time,lower_K=y[0],upper_K=y[1]))
        for budget,v in zip(p['point_error_halfwidths_K'],c['inversions'],strict=True):
            inversions.append(dict(parameter_index=i,error_halfwidth_K=budget,status=v['status'],reason=v.get('reason',''),hankel_lower=v['hankel_determinant'][0],hankel_upper=v['hankel_determinant'][1],maximum_source_relative_width=v.get('maximum_source_relative_width','')))
            if v['status']=='CERTIFIED_CONDITIONAL_ENCLOSURE':
                for name,y in v['parameters'].items(): parameters.append(dict(parameter_index=i,error_halfwidth_K=budget,parameter=name,source_value=c['parameters'][name],lower=y[0],upper=y[1],unit='J/K' if name in ['Cc','Cs','Cm'] else 'W/K'))
    for c in t['pairs']:
        for budget,status in zip(p['point_error_halfwidths_K'],c['decisions'],strict=True): pairs.append(dict(pair_index=c['pair_index'],view_id=c['view_id'],source_response_index=c['source_response_index'],candidate_response_index=c['candidate_response_index'],identity_control=c['parameters_identical'],parent_alias_status=c['parent_alias_status'],error_halfwidth_K=budget,status=status,maximum_gap_lower_K=c['maximum_distance_K'][0],maximum_gap_upper_K=c['maximum_distance_K'][1]))
    tables={'finite-thermal-inverse-observations.csv.gz':observations,'finite-thermal-inverse-inversions.csv.gz':inversions,'finite-thermal-inverse-parameters.csv.gz':parameters,'finite-thermal-inverse-views.csv':t['views'],'finite-thermal-inverse-pairs.csv.gz':pairs,'finite-thermal-inverse-groups.csv':r['pair_groups']}
    payloads={}; metadata={}
    for n,rows in tables.items():
        raw=csv_bytes(rows)
        if len(raw)>33554432: raise ValueError('32MiB CSV logical cap')
        payloads[n]=compressed(raw) if n.endswith('.gz') else raw
        metadata[n]={'rows':len(rows),'cells':sum(len(row) for row in rows),'canonical_bytes':len(raw),'canonical_sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(payloads[n]),'sha256':hashlib.sha256(payloads[n]).hexdigest()}
    result={'version':record.VERSION,'status':'PASS','scientific_pins':pins,'counts':r['counts'],'inverse_summary':r['inverse_summary'],'maximum_relative_enclosure_width':r['maximum_relative_enclosure_width'],'pair_groups':r['pair_groups'],'CSV':metadata,'CSV_rows':sum(x['rows'] for x in metadata.values()),'CSV_cells':sum(x['cells'] for x in metadata.values()),'worked_example_selection':'First parent-ordered parameter card;all budgets retained,descriptive exposed-case illustration','worked_example':t['responses'][0],
        'global_ideal_finite_sample_uniqueness_in_known_topology':True,'conditional_enclosure_not_noisy_point_uniqueness':True,'new_measurements':0,'physical_validation':False,'limits':p['limits']}
    return result,payloads

if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--check',action='store_true'); x=parser.parse_args(); r,payloads=analyze(); payloads['finite-thermal-inverse-analysis.json']=record.encoded(r)
    for n,raw in payloads.items():
        if x.check:
            if (OUT/n).read_bytes()!=raw: raise ValueError('analysis readback:'+n)
        else:
            with (OUT/n).open('xb') as f: f.write(raw)
    print({'status':'PASS','CSV_rows':r['CSV_rows'],'CSV_cells':r['CSV_cells'],'tables':len(r['CSV'])})
