"""Summarize the rational tape and verify FND-01 payload interchange."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/local-thermal-obstruction-v1'
OUT = OWNER / 'docs/results/2026/11-24'
PREFIX = 'local-thermal-obstruction-'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import record
from research_contracts import validate, verify_payloads

PARENT = OWNER / 'docs/results/2026/11-22/scale-obstruction-study.artifact.json'
UNITS = {'reading_error': 'K', 'temperature_rise': 'K', 'time': 's', 'actual_heat': 'W',
         'capacity': 'J/K', 'conductance': 'W/K', 'relative_diameter': '1'}


def save(path, result, check):
    if check:
        assert path.read_bytes() == record.encoded(result), path
    else:
        record.write(path, result)


def analysis(study, check):
    rows = record.read_tape(study['tape'])['rows']
    errors = {}
    for key in ('Cc', 'h'):
        population = [Q(r['cases'][key]['certified_error_K']) for r in rows]
        inherited_unrefuted = [err for r, err in zip(rows, population, strict=True)
                               if r['inherited_statuses'][0] == 'NOT_REFUTED_BY_COMMON_SCALE']
        errors[key] = {'min_K': min(population), 'max_K': max(population),
                       'old_unresolved_min_K': min(inherited_unrefuted),
                       'old_unresolved_max_K': max(inherited_unrefuted)}
    value = {'status': 'PASS', 'certified_error_ranges': errors, 'budgets': study['budgets'],
             'study_sha256': record.sha(STAGE / 'results/study.json'), 'physical_validation': False}
    save(OUT / (PREFIX + 'analysis.json'), value, check)


def errors(obj, expected_sources):
    found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
    if obj['units'] != UNITS:
        found.append({'code': 'thermal_certificate_units', 'path': 'units'})
    if obj['provenance']['source_refs'] != expected_sources:
        found.append({'code': 'thermal_certificate_source', 'path': 'provenance.source_refs'})
    return found


def contracts(study, check):
    old = record.load(PARENT)
    assert not validate(old, 'artifact', root=OWNER) and not verify_payloads(old, root=OWNER)
    assert old['payload_sha256'] == record.PINS['results/study.json']
    sources = ['urn:sha256:' + old['payload_sha256'], 'urn:sha256:' + record.PINS['results/audit.json'],
               'urn:sha256:' + record.PINS['results/tape.json.gz']]
    index = OUT / (PREFIX + 'fnd.json')
    date = record.load(index)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    revision = 'sha256:' + study['freeze_sha256']
    artifacts, checks = {}, []
    for label, payload in [('freeze', 'freeze.json'), ('study', 'results/study.json'),
                           ('audit', 'results/audit.json'), ('tape', record.TAPE)]:
        path = STAGE / payload
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-06:local-thermal-obstruction:1.0.0:' + label,
               'project_id': 'AE-06', 'artifact_type': 'SingleCoordinateThermalObstruction',
               'producer_version': revision, 'payload_schema': 'ae06/local-thermal-obstruction/' + label + '/1.0.0',
               'payload_path': str(path.relative_to(OWNER)), 'payload_sha256': record.sha(path),
               'units': UNITS, 'evidence_class': 'derived',
               'provenance': {'created_at': date, 'producer_revision': revision,
                              'source_refs': sources, 'parent_artifact_ids': [old['artifact_id']]},
               'limitations': study['limits']}
        assert not errors(obj, sources), label
        envelope = OUT / (PREFIX + label + '.artifact.json')
        save(envelope, obj, check)
        artifacts[envelope.name] = record.sha(envelope)
        for tamper in ('hash', 'producer', 'units', 'source'):
            fake = deepcopy(obj)
            if tamper == 'hash':
                fake['payload_sha256'] = '0' * 64
            elif tamper == 'producer':
                fake['producer_version'] = 'main'
            elif tamper == 'units':
                fake['units']['reading_error'] = 'W'
            else:
                fake['provenance']['source_refs'] = sources[:-1]
            rejected = errors(fake, sources)
            assert rejected, (label, tamper)
            checks.append({'artifact': label, 'tamper': tamper, 'rejected': True, 'structured_errors': rejected})
    save(index, {'status': 'PASS', 'created_at': date, 'artifacts': artifacts, 'checks': checks,
                 'parent_envelope_sha256': record.sha(PARENT), 'physical_validation': False}, check)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--check', action='store_true')
    a = cli.parse_args()
    value = record.load(STAGE / 'results/study.json')
    proof = record.load(STAGE / 'results/audit.json')
    assert value['status'] == proof['status'] == 'PASS' and value['budgets'] == proof['budgets']
    assert record.sha(STAGE / 'results/study.json') == proof['study_sha256']
    assert record.sha(STAGE / 'freeze.json') == value['freeze_sha256'] == proof['freeze_sha256']
    analysis(value, a.check)
    contracts(value, a.check)
    print('PASS: exact analysis, four FND-01 envelopes, 16 altered artifact refusals')
