"""Complete switch/candidate tables and source-stratified exact summaries."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import io
from pathlib import Path
import sys
OWNER=Path(__file__).resolve().parents[1];STAGE=OWNER/'successors/cooling-switch-v1';OUT=OWNER/'docs/results/2026/11-19'
sys.path.insert(0,str(STAGE));import record
FREEZE='af8a2487008d817f166fc7da15337ebfd4e6868eee3cc0fbd717081cde84255a'
STUDY='d03522d45f7cf3957863701e7994a832a7c88bdb42c880a7abe0187400047ccb'
AUDIT='def033b438840d6459ff459fcb989f6eef7ea6f5f908a02ac5a95910ef5da9d8'


def display(pair,places=12):
    lo,hi=map(Q,pair);s=10**places;a=lo.numerator*s//lo.denominator;b=-((-hi.numerator*s)//hi.denominator)
    def fmt(n):return ('-' if n<0 else '')+str(abs(n)//s)+'.'+str(abs(n)%s).zfill(places)
    return [fmt(a),fmt(b)]


def csv_bytes(rows):
    f=io.StringIO(newline='');w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return f.getvalue().encode()


def analyze():
    record.checked(FREEZE);assert record.sha(STAGE/'results/study.json')==STUDY and record.sha(STAGE/'results/audit.json')==AUDIT
    s=record.load(STAGE/'results/study.json');parent={r['case_id']:r for r in record.parent()['cases']};cases=[];slots=[];jets=[]
    for r in s['source_cases']:
        old=parent[r['case_id']];row={'case_id':r['case_id'],'system_id':r['system_id'],'parent_inverse_status':r['parent_inverse_status'],
            'parent_sensor_time_ratio':str(old['design']['sensor_time_ratio']),'parent_cooling_ratio':str(old['design']['second_cooling_ratio']),
            'candidates':len(r['candidates']),'complete_time_varying_output_alias':r['complete_time_varying_output_alias'],'self_only_repeated_cooling_control':r['self_only_repeated_cooling_control'],
            **r['source_parameters']};cases.append(row)
    for r in s['slots']:
        row={k:r[k] for k in ['slot_id','case_id','direction','heat_W','cooling_before_W_K','cooling_after_W_K','status']}
        row.update(readout_K=r['selector_features']['readout_at_switch_K'],first_derivative_K_s=r['selector_features']['first_derivative_K_s'],
            jump_K_s2=r['selector_features']['second_derivative_jump_K_s2'],selected_candidate_indices=';'.join(map(str,r['selected_candidate_indices'])),
            curvature_separation_K_s2='' if r['curvature_separation_K_s2'] is None else r['curvature_separation_K_s2'],
            half_gap_K_s2='' if r['equal_absolute_error_half_gap_K_s2'] is None else r['equal_absolute_error_half_gap_K_s2']);slots.append(row)
        for c in r['candidate_predictions']:
            flat={'slot_id':r['slot_id'],'candidate_index':c['candidate_index'],'status':r['status']}
            flat.update({f'derivative_{n}_K_s_minus_{n}':v for n,v in enumerate(c['output_derivatives'])});jets.append(flat)
    summaries={}
    for field,values in [('sensor_time_ratio',['1/2','1','101/100','2']),('second_cooling_ratio',['1/2','2','101/100','1'])]:
        rows=[]
        for value in values:
            chosen=[r for r in s['slots'] if r['heat_W']=='1' and parent[r['case_id']]['design'][field]==Q(value)]
            gaps=[Q(r['equal_absolute_error_half_gap_K_s2']) for r in chosen if r['equal_absolute_error_half_gap_K_s2'] is not None]
            row={'source_generator_'+field:value,'positive_heat_slots':len(chosen),'twins_distinguished':sum(r['status']=='TWO_CANDIDATES_DISTINGUISHED' for r in chosen),
                'continuum_persists':sum(r['status']=='CONTINUUM_PERSISTS' for r in chosen),'no_cooling_change':sum(r['status']=='NO_COOLING_CHANGE' for r in chosen),
                'half_gap_min_exact':str(min(gaps)) if gaps else '', 'half_gap_max_exact':str(max(gaps)) if gaps else ''}
            row['half_gap_min_lower_out12'],row['half_gap_max_upper_out12']=display([min(gaps),max(gaps)]) if gaps else ['',''];rows.append(row)
        summaries[field]=rows
    tables={'cooling-switch-cases.csv':cases,'cooling-switch-slots.csv':slots,'cooling-switch-jets.csv':jets};payloads={n:csv_bytes(v) for n,v in tables.items()}
    result={'version':record.VERSION,'status':'PASS','pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':s['counts'],'positive_heat_source_strata':summaries,
        'source_generator_strata_are_not_selector_inputs':True,'CSV':{n:{'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'rows':len(tables[n])} for n,b in payloads.items()},
        'new_measurements':0,'physical_validation':False,'physical_noise_or_actuator_bandwidth_identified':False,'finite_time_trajectory_enclosed':False,'operating_authority':'none'}
    return result,tables,payloads


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();obj,tables,payloads=analyze();payloads['cooling-switch-analysis.json']=record.encoded(obj)
    for n,b in payloads.items():
        if a.check:assert (OUT/n).read_bytes()==b,n
        else:
            with (OUT/n).open('xb') as f:f.write(b)
    print({'status':'PASS','CSV_rows':sum(len(v) for v in tables.values()),'CSV_cells':sum(len(r) for rows in tables.values() for r in rows),'CSV_bytes':sum(len(b) for n,b in payloads.items() if n.endswith('.csv'))})
