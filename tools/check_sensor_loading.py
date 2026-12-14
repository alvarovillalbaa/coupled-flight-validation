"""Complete-report corruption controls and FND artifact/raw-byte validation."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; OUT = OWNER/'docs/results/2026/11-19'; STAGE = OWNER/'successors/sensor-loading-v1'
sys.path.insert(0, str(STAGE)); sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import record
import audit
FREEZE = '8c22b5296cb65270db0d2f183d02f2f47d33e683850e897e70491b59508592bd'


def negative(check=False):
    source = record.load(STAGE/'results/study.json'); audit.validate(source, FREEZE)
    twin = next(i for i, c in enumerate(source['cases']) if c['inverse']['status'] == 'TWO_CANDIDATES')
    continuum = next(i for i, c in enumerate(source['cases']) if c['inverse']['status'] == 'CONTINUUM')
    repeated = next(i for i, c in enumerate(source['cases']) if c['inverse']['status'] == 'INSUFFICIENT_DISTINCT_COOLING')
    mutations = [
        ('missing-case', lambda d: d['cases'].pop()),
        ('missing-twin', lambda d: d['cases'][twin]['inverse']['candidates'].pop()),
        ('invented-unique', lambda d: d['cases'][twin]['inverse'].update(status='UNIQUE_GIVEN_SENSOR_FACTS')),
        ('source-truth', lambda d: d['cases'][twin]['source_parameters'].update(Cm=record.Q(1))),
        ('transfer-coefficient', lambda d: d['cases'][twin]['transfer_denominators'][0].__setitem__(3, record.Q(1))),
        ('continuum-endpoint', lambda d: d['cases'][continuum]['inverse']['continuum']['core_capacity_open_interval'].__setitem__(0, record.Q(1))),
        ('alias-signature', lambda d: d['cases'][continuum]['alias_witnesses'][0]['all_h_signature'][1].__setitem__(0, record.Q(0))),
        ('hidden-core-claim', lambda d: d['cases'][continuum]['hidden_core_DC'].update(upper='finite')),
        ('repeat-imputed-parameters', lambda d: d['cases'][repeated]['inverse'].update(candidates=[source['cases'][twin]['source_parameters']])),
        ('sensor-fact-status', lambda d: d['cases'][continuum]['conditional_sensor_facts']['known_sensor_branch_time']['inverse'].update(status='UNIQUE_GIVEN_SENSOR_FACTS')),
        ('physical-promotion', lambda d: d.update(physical_parameters_identified=True)),
        ('count', lambda d: d['counts'].update(cases=575))]
    checks = []
    for label, mutate in mutations:
        d = copy.deepcopy(source); mutate(d)
        try: audit.validate(d, FREEZE)
        except ValueError as e: checks.append({'case': label, 'rejected': True, 'reason': str(e)})
        else: raise AssertionError('report forgery accepted:'+label)
    result = {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
        'checker_sha256': record.sha(Path(__file__)), 'primary_physics_imported': False, 'study_sha256': record.sha(STAGE/'results/study.json')}
    path = OUT/'sensor-loading-negative-reports.json'
    if check: assert path.read_bytes() == record.encoded(result)
    else: record.write(path, result)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    record.checked(FREEZE)
    receipt = OUT/'sensor-loading-fnd.json'; created = record.load(receipt)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    payloads = [('freeze', 'successors/sensor-loading-v1/freeze.json'), ('source-binding', 'successors/sensor-loading-v1/source-binding.json'),
        ('study', 'successors/sensor-loading-v1/results/study.json'), ('audit', 'successors/sensor-loading-v1/results/audit.json'),
        ('analysis', 'docs/results/2026/11-19/sensor-loading-analysis.json')]
    checks = []; envelopes = []
    def errors(obj): return validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-06:sensor-loading:1.0.0:'+label, 'project_id': 'AE-06',
            'artifact_type': 'SensorLoadingIdentifiabilityEvidence', 'producer_version': 'sha256:'+FREEZE,
            'payload_schema': 'ae06/sensor-loading/'+label+'/1.0.0', 'payload_path': payload, 'payload_sha256': record.sha(OWNER/payload),
            'units': {'heat': 'W', 'capacity': 'J/K', 'conductance': 'W/K', 'time': 's', 'temperature_rise': 'K'}, 'evidence_class': 'derived',
            'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE, 'source_refs': ['urn:sha256:'+FREEZE], 'parent_artifact_ids': []},
            'limitations': ['Authored positive core/surface/loading-sensor topology and exact transfer matrix;no measured sensor or independently characterized cooling/heat/readout.',
                'Twins and continua are exact model ambiguities;hypothetical independent sensor facts are not inferred measurements or noisy-data calibration.',
                'Same prescribed-heat/readout transfer does not establish core,finite-state,electrothermal,motion or closed-loop equivalence. Ideal unbounded core ranges are not physical equipment limits.',
                'Arithmetic and FND integrity are not physical validation,formal proof,aircraft qualification,fresh installation or operating authority.']}
        assert not errors(obj), (label, errors(obj))
        path = OUT/('sensor-loading-'+label+'.artifact.json')
        if check: assert path.read_bytes() == record.encoded(obj)
        else: record.write(path, obj)
        envelopes.append({'path': path.name, 'sha256': record.sha(path)})
        for tamper in ['hash', 'path', 'mutable-producer']:
            bad = copy.deepcopy(obj)
            if tamper == 'hash': bad['payload_sha256'] = '0'*64
            elif tamper == 'path': bad['payload_path'] = '../escape.json'
            else: bad['producer_version'] = 'main'
            found = errors(bad); assert found, (label, tamper)
            checks.append({'artifact': label, 'tamper': tamper, 'rejected': True, 'structured_errors': found})
    result = {'status': 'PASS', 'created_at': created, 'envelopes': envelopes, 'structured_tamper_refusals': len(checks), 'checks': checks,
        'FND_source_changed': False, 'new_dataset_or_observations_claimed': False}
    if check: assert receipt.read_bytes() == record.encoded(result)
    else: record.write(receipt, result)
    print({'status': 'PASS', 'artifact_envelopes': len(envelopes), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=['negative', 'contracts']); p.add_argument('--check', action='store_true'); a = p.parse_args()
    globals()[a.mode](a.check)
