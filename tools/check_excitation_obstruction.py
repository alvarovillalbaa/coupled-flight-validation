"""Reopen the AE06 excitation bounds, exact summary and FND-01 evidence."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/excitation-obstruction-v1'
OUT = OWNER/'docs/results/2026/11-24'
PREFIX = 'excitation-obstruction-'
FREEZE = '236f78211d9f37e31caae255d490780b6e8d0761421ff5b0a2bf3dcb44f598e5'
sys.path[:0] = [str(STAGE),str(OWNER.parent/'research-contracts/src')]
import audit
import record
from research_contracts import validate, verify_payloads


def summary(value,p,pin):
    by_name = {n:[r['directions'][n] for r in value['rows']] for n in p['directions']}
    radii = {}
    for name,rows in by_name.items():
        radii[name] = {'peak_only':max(Q(r['reference_peak_radius_K']) for r in rows),
                       'energy_capped':[max(Q(r['reference_combined_radii_K'][k]) for r in rows)
                                        for k in range(len(p['reference_energy_J']))]}
    bounds = []
    for j,e in enumerate(p['error_budgets_K']):
        passing = [[r['directions'][n]['budgets'][j] for n in p['directions']] for r in value['rows']]
        quantities = {}
        for field in ('peak_threshold_at_horizon_W','energy_threshold_at_horizon_J'):
            axis = [max(Q(b[field]) for b in pair) for pair in passing]
            quantities[field] = [min(axis),max(axis)]
        duration = [tuple(max(Q(b['duration_threshold_at_peak_s'][k]) for b in pair) for k in range(2))
                    for pair in passing]
        quantities['shortest_duration_threshold_bracket_s'] = [min(a[k] for a in duration) for k in range(2)]
        quantities['longest_duration_threshold_bracket_s'] = [max(a[k] for a in duration) for k in range(2)]
        bounds.append({'epsilon_K':e,'both_alternatives':quantities})
    return {'status':'PASS','study_sha256':pin,'counts':value['counts'],'reference_peak_W':p['reference_peak_W'],
            'reference_horizon_s':p['reference_horizon_s'],'reference_energy_J':p['reference_energy_J'],
            'maximum_alias_radius_K':radii,'thresholds':bounds,'physical_validation':False}


def refused(value,p,pin):
    cases = [
        ('missing_source_card',lambda x:x['rows'].pop()),
        ('wrong_power_coefficient',lambda x:x['rows'][0]['directions']['h'].update(kernel_coefficient='0')),
        ('changed_duration_lower_sign',lambda x:x['rows'][0]['directions']['Cc']['budgets'][0]
         .update(duration_threshold_at_peak_s=['10','11'])),
        ('invented_energy_threshold',lambda x:x['rows'][0]['directions']['h']['budgets'][0]
         .update(energy_threshold_at_horizon_J='0')),
        ('source_tape_replaced',lambda x:x.update(source_tape_canonical_sha256='0'*64)),
        ('unsupported_sensor_port',lambda x:x.update(actuation='Known heat at the core')),
        ('unsupported_noise_rule',lambda x:x.update(sampling='Noisy analog closed loop with unbounded samples')),
        ('physical_promotion',lambda x:x.update(physical_validation=True)),
    ]
    result = []
    for label,change in cases:
        altered = deepcopy(value)
        change(altered)
        try:
            audit.evaluate(altered,FREEZE,pin,p)
        except ValueError as exc:
            result.append({'case':label,'reason':str(exc),'rejected':True})
        else:
            raise AssertionError(label)
    return result


def artifacts(p,created):
    parent = record.load(OUT/'local-thermal-obstruction-study.artifact.json')
    assert parent['payload_sha256'] == record.PINS['results/study.json']
    assert not validate(parent,'artifact',root=OWNER) and not verify_payloads(parent,root=OWNER)
    revision = 'sha256:'+FREEZE
    lineage = {'created_at':created,'producer_revision':revision,'parent_artifact_ids':[parent['artifact_id']],
               'source_refs':['urn:sha256:'+x for x in record.PINS.values()]}

    def errors(obj):
        failures = validate(obj,'artifact',root=OWNER)+verify_payloads(obj,root=OWNER)
        for k,v in [('units',p['units']),('producer_version',revision),('evidence_class','derived'),('provenance',lineage)]:
            if obj[k] != v:
                failures.append({'code':'excitation_obstruction_'+k,'path':k})
        return failures

    entries,denials = {},[]
    for role,relative in [('freeze','freeze.json'),('study','results/study.json'),('audit','results/audit.json')]:
        path = STAGE/relative
        obj = {'schema_version':'0.1.0','artifact_id':f'AE-06:excitation-obstruction:1.0.0:{role}',
               'project_id':'AE-06','artifact_type':'ThermalExcitationObstruction','producer_version':revision,
               'payload_schema':f'ae06/excitation-obstruction/{role}/1.0.0','payload_path':str(path.relative_to(OWNER)),
               'payload_sha256':record.sha(path),'units':p['units'],'evidence_class':'derived',
               'provenance':lineage,'limitations':p['limits']}
        assert not errors(obj)
        entries[PREFIX+role+'.artifact.json'] = obj
        for case,changes in [('hash',{'payload_sha256':'0'*64}),('producer',{'producer_version':'main'}),
                             ('units',{'units':{**p['units'],'absolute_heat_energy':'Wh'}}),
                             ('source',{'provenance':{**lineage,'source_refs':lineage['source_refs'][:-1]}})]:
            found = errors({**obj,**changes})
            assert found, (role,case)
            denials.append({'role':role,'case':case,'rejected':True,'structured_errors':found})
    return entries,denials


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true')
    a = cli.parse_args()
    p = record.checked(FREEZE)
    path,audit_path = [STAGE/f'results/{r}.json' for r in ('study','audit')]
    pin = record.sha(path)
    study = record.load(path)
    assert record.encoded(audit.evaluate(study,FREEZE,pin,p)) == audit_path.read_bytes()
    result = summary(study,p,pin)
    receipt = PREFIX+'portable.json'
    created = record.load(OUT/receipt)['created_at'] if a.check else datetime.now(timezone.utc).isoformat()
    entries,denials = artifacts(p,created)
    entries[receipt] = {'status':'PASS','created_at':created,'study_sha256':pin,'audit_sha256':record.sha(audit_path),
                        'analysis_sha256':record.digest(result),'checks':denials,'report_checks':refused(study,p,pin),
                        'artifact_sha256':{k:record.digest(v) for k,v in entries.items()},'physical_validation':False}
    entries[PREFIX+'analysis.json'] = result
    if not a.check:
        assert all(not (OUT/n).exists() for n in entries)
    for n,v in entries.items():
        if a.check:
            assert (OUT/n).read_bytes() == record.encoded(v),n
        else:
            record.write(OUT/n,v)
    print('PASS: exact threshold ranges, three FND-01 envelopes, twelve artifact and eight report refusals')


if __name__ == '__main__':
    main()
