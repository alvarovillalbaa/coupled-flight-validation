"""Exact inverse identities and Decimal100 convolution; no primary imports."""
import argparse
from decimal import Context, Decimal as D, localcontext
from fractions import Fraction as Q
from pathlib import Path
import sys
import time
import common

CONTEXT=Context(prec=100)

def need(value,message):
    if not value:raise AssertionError(message)

def decimal(q):
    q=Q(q);return D(q.numerator)/D(q.denominator)

def real(record):return decimal(record['rational'])+decimal(record['sqrt_coefficient'])*decimal(record['radicand']).sqrt()

def inverse(definition,row):
    poles=list(map(Q,definition['poles']));h=Q(5);beta=Q(2,5);alpha=Q(3,5)
    need(row['id']==definition['id'] and row['poles_s_inv']==poles and row['h_W_K']==h,'triad identity')
    slots=row['inverse_slots'];need(len(slots)==6,'six scheduled inverse slots')
    known={};unique=[];sqrt_predicates=identities=0
    for index,r in enumerate(slots):
        role,sign=index//2,(-1 if index%2==0 else 1)
        rates=[p for i,p in enumerate(poles) if i!=role];a,b=sum(rates,Q(0)),rates[0]*rates[1]
        discriminant=a*a-4*b/beta
        need((r['id'],r['sensor_pole_index'],r['root_sign'],r['tau_s'],r['thermal_a_s_inv'],r['thermal_b_s_inv2'],r['discriminant_s_inv2'])==
             (f'role-{role}-root-{sign:+d}',role,sign,1/poles[role],a,b,discriminant),'complete role/branch identity')
        if discriminant<0:
            need(r['status']=='NO_REAL_CAPACITY' and r['parameters'] is None and r['duplicate_of'] is None,'negative discriminant retained');continue
        need(r['status']=='COMPATIBLE','real capacity branch status')
        c,g=r['parameters']['capacity_J_K'],r['parameters']['conductance_W_K']
        need(c['radicand']==g['radicand']==discriminant,'quadratic field')
        u,v=c['rational'],c['sqrt_coefficient'];x,y=g['rational'],g['sqrt_coefficient']
        need(u==h*a/(2*b) and v==sign*h/(2*b),'complete Vieta root branches')
        lo,hi=r['certificate']['sqrt_interval']
        need(0<=lo<=hi and lo*lo<=discriminant<=hi*hi,'sqrt enclosure');sqrt_predicates+=3
        need(hi-lo<=Q(1,2**80),'sqrt width')
        bounds=sorted((u+v*lo,u+v*hi));factor=alpha*beta*b/h
        need(r['certificate']['capacity_interval_J_K']==bounds and bounds[0]>0,'capacity support')
        need(r['certificate']['conductance_interval_W_K']==[factor*z*z for z in bounds] and factor*bounds[0]**2>0,'conductance support')
        # Verify the forward normalized thermal coefficients in Q(sqrt(d)).
        need((a*alpha*beta*u-x-alpha*h,a*alpha*beta*v-y)==(0,0),'thermal coefficient a')
        need((b*alpha*beta*(u*u+v*v*discriminant)-h*x,b*alpha*beta*2*u*v-h*y)==(0,0),'thermal coefficient b');identities+=2
        need((b*(u*u+v*v*discriminant)-a*h*u+h*h/beta,b*2*u*v-a*h*v)==(0,0),'capacity inverse polynomial');identities+=1
        signature=(r['tau_s'],a,b,sign if discriminant else 0);previous=known.get(signature)
        need(r['duplicate_of']==previous,'duplicate triple disposition')
        if previous is None:known[signature]=r['id'];unique.append(r)
    need(row['distinct_parameter_triples']==len(unique),'distinct triple count')
    groups={str(c['tau_s']):[v['id'] for v in unique if v['tau_s']==c['tau_s']] for c in unique}
    need(row['exact_tau_conditioned_candidates']==groups,'known tau conditioning')
    return unique,{'sqrt_enclosure_predicates':sqrt_predicates,'exact_forward_or_inverse_identity_groups':identities}

def observed_integrals(poles,t,h):
    """Unit step and its integral from the measured transfer alone."""
    if t<=0:return D(0),D(0)
    t=decimal(t);h=decimal(h);rates=list(map(decimal,poles))
    if len(set(rates))==3:
        transient=area=D(0)
        for i,rate in enumerate(rates):
            a=D(1)
            for j,other in enumerate(rates):
                if j!=i:a*=other/(other-rate)
            e=(-rate*t).exp();transient+=a*e;area+=a*(1-e)/rate
    else:
        need(len(set(rates))==2,'registered repeated-pole support')
        rate=next(x for x in rates if rates.count(x)==2);other=next(x for x in rates if x!=rate)
        c=rate*rate/(rate-other)**2;a=1-c;b=rate*a+other*c
        e=(-rate*t).exp();f=(-other*t).exp()
        transient=(a+b*t)*e+c*f
        area=a*(1-e)/rate+b*(1-e*(1+rate*t))/rate**2+c*(1-f)/other
    return (1-transient)/h,(t-area)/h

def surface_integrals(rates,t,h):
    """True surface unit step, derivative, first and second integrals."""
    if t<=0:return (D(0),)*4
    a,b=map(decimal,rates);t=decimal(t);h=decimal(h)
    need(a!=b,'positive coupled two-node plant has distinct thermal poles')
    ea,eb=(-a*t).exp(),(-b*t).exp();den=h*(b-a)
    step=D(1)/h-(b*ea-a*eb)/den
    derivative=a*b*(ea-eb)/den
    integral=t/h-(b*(1-ea)/a-a*(1-eb)/b)/den
    second=t*t/(2*h)-(b*(t/a-(1-ea)/a**2)-a*(t/b-(1-eb)/b**2))/den
    return step,derivative,integral,second

def response(poles,rates,t,h,profile):
    def values(at):
        z,z_int=observed_integrals(poles,at,h);s,sp,si,sii=surface_integrals(rates,at,h)
        return (z,s,sp,si),(z_int,si,s,sii)
    step,ramp=values(t);old_step,old_ramp=values(max(0,t-60))
    if profile=='step':return tuple(100*v for v in step)
    if profile=='pulse':return tuple(300*(x-y) for x,y in zip(step,old_step,strict=True))
    if profile=='ramp':return tuple(D(10)/3*(x-y) for x,y in zip(ramp,old_ramp,strict=True))
    raise ValueError('unknown analytic probe')

def inspect(settings,report):
    need(report['status']=='PASS' and report['version']==common.VERSION and report['freeze_sha256']==common.sha(common.HERE/'freeze.json'),'capture binding')
    need(len(report['rows'])==3,'three transfer functions')
    solves=comparisons=energy_comparisons=sqrt_predicates=identities=0
    maximum=maximum_fine=maximum_energy=D(0);summaries=[];began=time.monotonic()
    max_balance=max_refinement=max_equal=0.
    for definition,row in zip(settings['pole_triads_s_inv_exact'],report['rows'],strict=True):
        unique,counts=inverse(definition,row);sqrt_predicates+=counts['sqrt_enclosure_predicates'];identities+=counts['exact_forward_or_inverse_identity_groups']
        expected=[(c['id'],p) for c in unique for p in settings['probes']]
        need([(r['candidate_id'],r['profile']) for r in row['runs']]==expected,'complete run order')
        by={c['id']:c for c in unique}
        for run in row['runs']:
            need([r['step_s'] for r in run['resolutions']]==settings['steps_s'],'resolution support')
            c=by[run['candidate_id']];capacity=real(c['parameters']['capacity_J_K']);g=real(c['parameters']['conductance_W_K']);h=decimal(row['h_W_K'])
            rates=[p for i,p in enumerate(row['poles_s_inv']) if i!=c['sensor_pole_index']]
            for resolution in run['resolutions']:
                if time.monotonic()-began>120:raise TimeoutError('audit120s cap')
                solves+=1;need([r[0] for r in resolution['trace']]==settings['readback_times_s'],'all declared samples')
                for sample in resolution['trace']:
                    t=sample[0];z,s,sp,si=response(row['poles_s_inv'],rates,t,row['h_W_K'],run['profile'])
                    core=(1+h/g)*s+decimal(Q(2,5))*capacity*sp/g
                    for actual,reference in zip(sample[1:4],(core,s,z),strict=True):
                        error=abs(D.from_float(actual)-reference);maximum=max(maximum,error);comparisons+=1
                        if resolution['step_s']==.125:maximum_fine=max(maximum_fine,error)
                    stored=capacity*(decimal(Q(3,5))*core+decimal(Q(2,5))*s);rejected=h*si
                need(resolution['input_J']==(12000 if run['profile']=='step' else 18000),'heat input')
                energy=abs(D.from_float(resolution['rejected_J'])-rejected)/D(resolution['input_J'])
                storage_error=abs(D.from_float(resolution['stored_J'])-stored)/D(resolution['input_J'])
                energy_comparisons+=2
                if resolution['step_s']==.125:maximum_energy=max(maximum_energy,energy,storage_error)
                need(resolution['balance_relative']<=settings['gates']['balance_relative'],'thermal ledger gate')
                last=resolution['trace'][-1]
                actual_stored=capacity*(decimal(Q(3,5))*D.from_float(last[1])+decimal(Q(2,5))*D.from_float(last[2]))
                need(last[4]==resolution['rejected_J'],'rejected heat trace/ledger parity')
                need(abs(D.from_float(resolution['stored_J'])-actual_stored)/D(resolution['input_J'])<=D('1e-11'),'stored heat trace/ledger parity')
                need(abs(D(resolution['input_J'])-actual_stored-D.from_float(last[4]))/D(resolution['input_J'])<=D('1e-11'),'independent heat balance')
                max_balance=max(max_balance,resolution['balance_relative'])
            difference=max(abs(a-b) for x,y in zip(run['resolutions'][0]['trace'],run['resolutions'][-1]['trace'],strict=True) for a,b in zip(x[1:4],y[1:4],strict=True))
            need(difference<=settings['gates']['refinement_sample_absolute_K'],'refinement gate')
            max_refinement=max(max_refinement,difference)
        for profile in settings['probes']:
            traces=[r['resolutions'][-1]['trace'] for r in row['runs'] if r['profile']==profile]
            for trace in traces[1:]:max_equal=max(max_equal,max(abs(x[3]-y[3]) for x,y in zip(traces[0],trace,strict=True)))
        summaries.append({'id':row['id'],'distinct_parameter_triples':len(unique),'known_tau_counts':{k:len(v) for k,v in row['exact_tau_conditioned_candidates'].items()},
                          'negative_slots':sum(c['status']=='NO_REAL_CAPACITY' for c in row['inverse_slots']),
                          'duplicate_slots':sum(c['duplicate_of'] is not None for c in row['inverse_slots'])})
    need(maximum_fine<=D(str(settings['gates']['fine_analytic_sample_absolute_K'])),'fine analytic temperature gate')
    need(maximum_energy<=D(str(settings['gates']['fine_analytic_energy_relative'])),'fine analytic energy gate')
    expected_summary={'inverse_slots':18,'distinct_parameter_triples':sum(s['distinct_parameter_triples'] for s in summaries),
                      'compatible_slots':sum(c['status']=='COMPATIBLE' for r in report['rows'] for c in r['inverse_slots']),
                      'negative_slots':sum(s['negative_slots'] for s in summaries),'duplicate_slots':sum(s['duplicate_slots'] for s in summaries),'trajectory_solves':solves}
    for key,value in expected_summary.items():need(report['summary'][key]==value,'capture accounting: '+key)
    for key,value in [('maximum_balance_relative',max_balance),('maximum_refinement_sample_K',max_refinement),('maximum_equal_transfer_fine_sample_K',max_equal)]:
        need(report['summary'][key]==value,'capture numerical readback: '+key)
    need(max_equal<=settings['gates']['same_transfer_sample_absolute_K'],'same-transfer output check')
    return {'cases':summaries,'counts':{**expected_summary,'Decimal100_temperature_comparisons':comparisons,'Decimal100_energy_comparisons':energy_comparisons,
                                      'sqrt_enclosure_predicates':sqrt_predicates,'exact_forward_or_inverse_identity_groups':identities},
            'maximum_all_step_temperature_error_K':str(maximum),'maximum_fine_temperature_error_K':str(maximum_fine),'maximum_fine_energy_relative_error':str(maximum_energy)}

def independent_process():
    forbidden={common.HERE/'model.py',common.HERE/'study.py'}
    for value in list(sys.modules.values()):
        filename=getattr(value,'__file__',None)
        if filename and Path(filename).resolve() in forbidden:raise AssertionError('audit imported primary code')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=('audit','audit-replay'))
    parser.add_argument('--freeze-sha256',required=True);parser.add_argument('--study-sha256',required=True);parser.add_argument('--audit-sha256');args=parser.parse_args()
    settings=common.checked(args.freeze_sha256);independent_process();target=common.HERE/'results/audit.json'
    try:
        need(common.sha(common.HERE/'results/study.json')==args.study_sha256,'external study mismatch')
        with localcontext(CONTEXT):result=inspect(settings,common.load(common.HERE/'results/study.json'))
        result.update({'version':common.VERSION,'status':'PASS','freeze_sha256':args.freeze_sha256,'study_sha256':args.study_sha256,
                       'primary_modules_imported':False,'new_measurements':0,'physical_validation':False,'shared_written_topology':True,'operating_authority':'none'})
        independent_process()
        if args.mode=='audit':common.write(target,result)
        else:
            need(common.sha(target)==args.audit_sha256,'external audit mismatch');need(target.read_bytes()==common.encoded(result),'exact audit replay differs')
        print({'mode':args.mode,'status':'PASS','sha256':common.sha(target),'counts':result['counts']})
    except Exception as exc:
        path=common.HERE/'results'/('first-failure-'+args.mode+'.json')
        if not path.exists():common.write(path,{'status':'FAIL','mode':args.mode,'type':type(exc).__name__,'reason':str(exc),'freeze_sha256':args.freeze_sha256})
        raise

if __name__=='__main__':main()
