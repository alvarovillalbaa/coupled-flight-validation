"""Complete frozen cohort, no outcome-dependent tuning or omitted refusals."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import record
from forward import readings
from inverse import finite

def pair_table(responses,old,protocol):
    out=[]; counts=Counter()
    for i,p in enumerate(old['pairs']):
        s=responses[p['source_response_index']]['observations_K']; c=responses[p['candidate_response_index']]['observations_K']
        distances=[]
        for x,y in zip(s,c,strict=True):
            a,b=Q(y[0])-Q(x[1]),Q(y[1])-Q(x[0])
            distances.append([Q(0),Q(0)] if p['parameters_identical'] else [max(Q(0),a,-b),max(abs(a),abs(b))])
        lower=max(d[0] for d in distances); upper=max(d[1] for d in distances)
        decisions=[]
        for B in map(Q,protocol['point_error_halfwidths_K']):
            code='OVERLAPPING_BOXES' if upper<=2*B else 'DISJOINT_BOXES' if lower>2*B else 'ARITHMETIC_UNRESOLVED'
            decisions.append(code); counts[str(B),p['parameters_identical'],code]+=1
        out.append(dict(p,pair_index=i,distances_K=distances,maximum_distance_K=[lower,upper],decisions=decisions))
    groups=[{'error_halfwidth_K':B,'identity_controls':same,**{n:counts[B,same,n] for n in ['OVERLAPPING_BOXES','DISJOINT_BOXES','ARITHMETIC_UNRESOLVED']}} for B in protocol['point_error_halfwidths_K'] for same in [False,True]]
    return out,groups

def run(pin,mode):
    p=record.checked(pin); old=record.parent(); responses=[]; counts=Counter(); widths={}
    for i,card in enumerate(old['responses']):
        source=record.parameters(card['parameters']); y=readings(source,p); inversions=[]
        for B in map(Q,p['point_error_halfwidths_K']):
            r=finite(y,Q(p['step_W']),Q(p['spacing_s']),B); counts[str(B),r['status'],r.get('reason','')]+=1
            if r['status']=='CERTIFIED_CONDITIONAL_ENCLOSURE':
                relative=[]
                for n,x in zip(record.NAMES,source,strict=True):
                    a,b=map(Q,r['parameters'][n])
                    if not a<=x<=b: raise ValueError('blind inverse excludes source:'+str(i)+':'+n)
                    relative.append((b-a)/x)
                r['maximum_source_relative_width']=max(relative)
                widths[str(B)]=max(widths.get(str(B),Q(0)),max(relative))
            inversions.append(r)
        responses.append({'parameter_index':i,'parameters':card['parameters'],'observations_K':y,'inversions':inversions})
        if (i+1)%100==0: print(json.dumps({'synthesized_and_inverted':i+1}),flush=True)
    pairs,groups=pair_table(record.pack(responses),old,p)
    tape={'responses':responses,'views':old['views'],'pairs':pairs}
    binding=record.tape(tape,mode)
    summary=[{'error_halfwidth_K':B,'status':s,'reason':r,'count':n} for (B,s,r),n in sorted(counts.items())]
    report={'version':record.VERSION,'status':'PASS','freeze_sha256':pin,'parent_study_sha256':record.PINS['results/study.json'],'parent_audit_sha256':record.PINS['results/audit.json'],
        'counts':p['counts'],'inverse_summary':summary,'maximum_relative_enclosure_width':widths,'pair_groups':groups,'tape':binding,
        'global_ideal_finite_sample_uniqueness_in_known_topology':True,'noisy_point_uniqueness_claimed':False,'new_measurements':0,'physical_validation':False,'native_admission':False,'operating_authority':'none','limits':p['limits']}
    return report

if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('mode',choices=['capture','replay']); a.add_argument('--freeze-sha256',required=True); a.add_argument('--study-sha256'); x=a.parse_args()
    if x.mode=='capture': record.write(record.HERE/'results/first-study-attempt.json',{'freeze_sha256':x.freeze_sha256,'preserve_on_failure':True})
    r=run(x.freeze_sha256,x.mode); path=record.HERE/'results/study.json'
    if x.mode=='capture': record.write(path,r)
    elif record.sha(path)!=x.study_sha256 or path.read_bytes()!=record.encoded(r): raise ValueError('exact study replay differs')
    print(json.dumps({'status':'PASS','study_sha256':record.sha(path),'inverse_summary':r['inverse_summary'],'pair_groups':r['pair_groups']}))
