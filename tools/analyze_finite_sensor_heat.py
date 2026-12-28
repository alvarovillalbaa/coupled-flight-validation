"""All response,view,pair,decision,stratum and profile-transition tables."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import gzip
import hashlib
import io
from itertools import product
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1]; STAGE=OWNER/'successors/finite-sensor-heat-v1'; OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE)); import record
FREEZE='ff8a52037fc218314f451a56bd86ea692b79777fed86f1d6169bebb14dbec243'
STUDY='cedc1d1b348ad1f3de4a86f5a1b3186c37d00931f154d43618e692ea743ee32c'
AUDIT='7ade2668701f71d342c4fee105ae1a3f19a7c81e153867c767f7a7f4db1aabfb'
def csv_bytes(rows):
    columns=list(dict.fromkeys(k for r in rows for k in r)); stream=io.StringIO(newline=''); writer=csv.DictWriter(stream,columns,lineterminator='\n'); writer.writeheader(); writer.writerows(rows)
    return stream.getvalue().encode(),[{k:r.get(k,'') for k in columns} for r in rows]
def compressed(raw):
    stream=io.BytesIO()
    with gzip.GzipFile(filename='',fileobj=stream,mode='wb',mtime=0) as z: z.write(raw)
    return stream.getvalue()
def analyze():
    p=record.checked(FREEZE); r=record.load(STAGE/'results/study.json'); a=record.load(STAGE/'results/audit.json'); cfg=record.load(STAGE/'inputs.json')
    if record.sha(STAGE/'results/study.json')!=STUDY or record.sha(STAGE/'results/audit.json')!=AUDIT or a['study_sha256']!=STUDY or a['summary']!=r['counts']: raise ValueError('outcome identity')
    tape=record.read_tape(r['tape']); responses=[]; pairs=[]; distances=[]; decisions=[]; transitions=[]; names={v:k for k,v in cfg['status_codes'].items()}
    for i,response in enumerate(tape['responses']):
        for j,time in enumerate(cfg['sample_times_s']):
            box=response['temperature_boxes_K_per_W'][j]
            responses.append({'response_index':i,**response['parameters'],'time_s':time,**{node+'_'+bound+'_K_per_W_exact':box[k][b] for k,node in enumerate(['core','mount','sensor']) for b,bound in enumerate(['lower','upper'])},
                'response_maximum_width_K_per_W_exact':response['maximum_width_K_per_W'],'numerical_width_status':response['numerical_width_status']})
    for i,pair in enumerate(tape['pairs']):
        pairs.append({'pair_index':i,**{k:pair[k] for k in ['view_id','parent_witness_index','parent_alias_status','source_response_index','candidate_response_index','parameters_identical']},'steady_limit_unit_gap_exact':pair['distance_boxes_K_per_W'][4][0]})
        for j,(lo,hi) in enumerate(pair['distance_boxes_K_per_W']):
            distances.append({'pair_index':i,'distance_slot':j,'parent_alias_status':pair['parent_alias_status'],'time_s':cfg['distance_slot_times_s'][j],
                'steady_state_limit':j==4,'unit_heat_absolute_gap_lower_K_per_W_exact':lo,'unit_heat_absolute_gap_upper_K_per_W_exact':hi})
    lookup={}
    for i,ai,pi,bi,code in tape['decisions']:
        lookup[i,ai,pi,bi]=code
        decisions.append({'pair_index':i,'parent_alias_status':tape['pairs'][i]['parent_alias_status'],'heat_index':ai,'sensor_heat_W_exact':cfg['sensor_heat_steps_W'][ai],
            'profile_id':cfg['protocols'][pi]['id'],'budget_index':bi,'error_halfwidth_K_exact':cfg['point_error_halfwidths_K'][bi],'status_code':code,'status':names[code]})
    contrasts=[(1,4),(2,4),(3,4),(1,2),(2,3),(3,5)]
    for status,ai,bi,(left,right) in product(cfg['parent_alias_statuses'],range(2),range(3),contrasts):
        chosen=[i for i,pair in enumerate(tape['pairs']) if pair['parent_alias_status']==status]; counter=Counter((lookup[i,ai,left,bi],lookup[i,ai,right,bi]) for i in chosen)
        if right==4 and any(lookup[i,ai,left,bi]==1 and lookup[i,ai,right,bi]!=1 for i in chosen): raise ValueError('combined profile lost a single-reading certificate')
        transitions.append({'parent_alias_status':status,'sensor_heat_W_exact':cfg['sensor_heat_steps_W'][ai],'error_halfwidth_K_exact':cfg['point_error_halfwidths_K'][bi],
            'left_profile':cfg['protocols'][left]['id'],'right_profile':cfg['protocols'][right]['id'],'pairs':len(chosen),
            **{names[x]+'_TO_'+names[y]:counter[x,y] for x in range(3) for y in range(3)}})
    tables={'finite-sensor-heat-responses.csv.gz':responses,'finite-sensor-heat-source-views.csv':tape['views'],'finite-sensor-heat-pairs.csv':pairs,
        'finite-sensor-heat-distances.csv.gz':distances,'finite-sensor-heat-decisions.csv.gz':decisions,'finite-sensor-heat-groups.csv':r['groups'],'finite-sensor-heat-transitions.csv':transitions}
    payloads={}; metadata={}
    for n,rows in tables.items():
        raw,tables[n]=csv_bytes(rows)
        if len(raw)>16777216: raise ValueError('16MiB canonical CSV cap')
        payloads[n]=compressed(raw) if n.endswith('.gz') else raw
        metadata[n]={'canonical_sha256':hashlib.sha256(raw).hexdigest(),'canonical_bytes':len(raw),'sha256':hashlib.sha256(payloads[n]).hexdigest(),'bytes':len(payloads[n]),'rows':len(rows)}
    first=next(i for i,pair in enumerate(tape['pairs']) if not pair['parameters_identical']); example=[]
    for ai in range(2):
        for pi,profile in enumerate(cfg['protocols']):
            pair=tape['pairs'][first]; q=Q(cfg['sensor_heat_steps_W'][ai]); slots=profile['distance_slots']; lo=q*max(Q(pair['distance_boxes_K_per_W'][j][0]) for j in slots); hi=q*max(Q(pair['distance_boxes_K_per_W'][j][1]) for j in slots)
            example.append({'pair_index':first,'heat_W':str(q),'profile_id':profile['id'],'absolute_gap_K_exact':[str(lo),str(hi)],'status_at_0p0001K':names[lookup[first,ai,pi,1]]})
    obj={'version':record.VERSION,'status':'PASS','pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':r['counts'],'groups':r['groups'],'transitions':transitions,
        'worked_example_selection':'First parent-ordered nontrivial alias;all profiles and amplitudes retained. Descriptive exposed-case illustration,not a selected validation cohort.',
        'worked_example_pair':tape['pairs'][first],'worked_example_readings':example,'CSV':metadata,'CSV_rows':sum(len(t) for t in tables.values()),'CSV_cells':sum(len(row) for table in tables.values() for row in table),
        'finite_sample_global_inverse_established':False,'physical_noise_or_heat_delivery_calibrated':False,'physical_validation':False,'new_measurements':0,'limits':p['limits']}
    return obj,tables,payloads
if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--check',action='store_true'); a=parser.parse_args(); obj,tables,payloads=analyze(); payloads['finite-sensor-heat-analysis.json']=record.encoded(obj)
    for n,b in payloads.items():
        if a.check:
            if (OUT/n).read_bytes()!=b: raise ValueError('analysis readback:'+n)
        else:
            with (OUT/n).open('xb') as stream: stream.write(b)
    print({'status':'PASS','tables':{n:len(v) for n,v in tables.items()},'CSV_rows':obj['CSV_rows'],'CSV_cells':obj['CSV_cells']})
