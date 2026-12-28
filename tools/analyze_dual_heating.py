"""Complete calibrated-inverse/old-alias/unknown-gain tables with exact pins."""
import argparse
import csv
import io
from pathlib import Path
import sys

OWNER=Path(__file__).resolve().parents[1]; STAGE=OWNER/'successors/dual-heating-v1'; OUT=OWNER/'docs/results/2026/11-20'
sys.path.insert(0,str(STAGE)); import record
FREEZE='684e966fb6f51f29017f02d9c1f5125e7b7f7ce417988cd60f8dba348d09467b'
STUDY='01d97c5675b3790befd14a5523baf6a175be48e1400804aae50b4916c55c95c4'
AUDIT='ed11cd7a9d1293426029d7ee5660a7c240cdaf95c4e2b7f29c614fe9859668fc'
NAMES=['Cc','Cs','Cm','k','g','h']


def accepted():
    protocol=record.checked(FREEZE)
    if record.sha(STAGE/'results/study.json')!=STUDY or record.sha(STAGE/'results/audit.json')!=AUDIT: raise ValueError('external result pins differ')
    report=record.load(STAGE/'results/study.json'); audit=record.load(STAGE/'results/audit.json')
    if audit['status']!='PASS' or audit['study_sha256']!=STUDY or audit['freeze_sha256']!=FREEZE: raise ValueError('accepted audit differs')
    return protocol,report,audit


def analyze():
    protocol,report,audit=accepted(); parent=record.source(protocol)
    tables={'dual-heating-settings.csv':[],'dual-heating-aliases.csv':[],
        'dual-heating-continua.csv':[],'dual-heating-scales.csv':[],'dual-heating-parent-cases.csv':[]}
    for v in report['views']:
        row={k:v[k] for k in ['view_id','source_case_id','setting_role','parent_inverse_status']}
        row['inverse_status']=v['inverse']['status']; row.update(v['inverse']['parameters'])
        row.update({'P'+str(i):x for i,x in enumerate(v['P'])}); row.update({'N'+str(i):x for i,x in enumerate(v['N'])})
        tables['dual-heating-settings.csv'].append(row)
    for a in report['aliases']:
        row={k:a[k] for k in ['view_id','parent_witness_index','status','core_P_unchanged']}
        row['different_sensor_numerator_indices']='|'.join(map(str,a['different_sensor_numerator_indices']))
        row.update({'candidate_'+n:a['candidate_parameters'][n] for n in NAMES})
        row.update({'sensor_N'+str(i):x for i,x in enumerate(a['sensor_N'])}); tables['dual-heating-aliases.csv'].append(row)
    for a in report['continuum_certificates']:
        tables['dual-heating-continua.csv'].append({k:a[k] for k in ['view_id','endpoint_capacity_sum','common_branch_time','h']}|{
            'core_capacity_lower_open':a['open_core_capacity_interval'][0],'core_capacity_upper_open':a['open_core_capacity_interval'][1]}|{
            k:a[k] for k in ['sensor_N0','derivative','whole_open_family_distinguished','physical_parameter_range']})
    for s in report['unknown_gain_scale_views']:
        row={k:s[k] for k in ['view_id','scale','actual_heat_per_nominal_command_gain','independent_absolute_cooling_or_thermal_scale_supplied','status']}
        row.update({'physical_'+n:s['physical_network_parameters'][n] for n in NAMES})
        for label in ['thermal_P','thermal_N','effective_command_P','effective_command_N']:
            row.update({label+str(i):x for i,x in enumerate(s[label])})
        tables['dual-heating-scales.csv'].append(row)
    for c in parent['cases']:
        tables['dual-heating-parent-cases.csv'].append({'source_case_id':c['case_id'],'source_system_id':c['system_id'],
            'old_inverse_status':c['inverse']['status'],'cooling_1_W_K':str(c['cooling_W_K'][0]),
            'cooling_2_W_K':str(c['cooling_W_K'][1]),'old_alias_witnesses':len(c['alias_witnesses'])})
    payloads={}
    for name,rows in tables.items():
        stream=io.StringIO(newline=''); writer=csv.DictWriter(stream,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader(); writer.writerows(rows); payloads[name]=stream.getvalue().encode()
    result={'status':'PASS','pins':{'freeze':FREEZE,'study':STUDY,'audit':AUDIT},'counts':report['counts'],'audit_counts':audit,
        'worked_first_setting':report['views'][0],'worked_first_scale':report['unknown_gain_scale_views'][0],
        'CSV_rows':sum(len(v) for v in tables.values()),'CSV_cells':sum(sum(len(r) for r in v) for v in tables.values()),
        'parent_labels_changed':False,'new_measurements':0,'physical_validation':False,
        'absolute_input_gain_is_an_assumption':True,'finite_noisy_identifiability_established':False,'limits':protocol['limits']}
    return result,tables,payloads


if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--check',action='store_true'); a=p.parse_args()
    result,tables,payloads=analyze(); outputs={OUT/n:raw for n,raw in payloads.items()}|{OUT/'dual-heating-analysis.json':record.encoded(result)}
    for path,raw in outputs.items():
        if a.check: assert path.read_bytes()==raw,path
        else:
            with path.open('xb') as stream: stream.write(raw)
    for name,wanted in tables.items():
        actual=list(csv.DictReader(io.StringIO((OUT/name).read_text(),newline='')))
        assert actual==[{k:str(v) for k,v in row.items()} for row in wanted]
    print({'status':'PASS','counts':result['counts'],'CSV_rows':result['CSV_rows'],'CSV_cells':result['CSV_cells']})
