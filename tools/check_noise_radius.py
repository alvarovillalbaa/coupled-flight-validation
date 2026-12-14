"""Targeted mathematical certificate refusals and local FND interchange."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/noise-radius-v1'
OUT = OWNER/'docs/results/2026/11-21'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_noise_radius import pins, analyze

UNITS = {'reading_error': 'K', 'time': 's', 'actual_heat': 'W', 'capacity': 'J/K', 'conductance': 'W/K', 'relative_diameter': '1'}


def refused(label, call):
    try:
        call()
    except (AssertionError, ValueError, ArithmeticError, KeyError, IndexError, TypeError, StopIteration) as exc:
        return {'case': label, 'rejected': True, 'structured_errors': [{'code': 'thermal_noise_certificate_refused', 'message': str(exc)}]}
    raise AssertionError('forgery admitted: '+label)


def header(report, p, scientific):
    assert report['status'] == 'PASS' and report['version'] == record.VERSION
    assert report['freeze_sha256'] == scientific['freeze.json'] and report['relative_diameter_target'] == p['relative_diameter']
    assert report['source_study_sha256'] == record.sha(record.PARENT/'results/study.json')
    assert report['limits'] == p['limits'] and report['uniform_doubled_error_box'] is True
    assert not any(report[k] for k in ['maximal_noise_tolerance_claimed', 'statistical_coverage_claimed', 'noisy_point_uniqueness_claimed', 'physical_validation', 'native_admission'])
    assert report['new_measurements'] == 0 and report['operating_authority'] == 'none'
    assert report['counts']['source_cards'] == report['counts']['radius_roles'] == 1328 and report['counts']['fixed_positive_error_roles'] == 2656


def negative(check=False):
    scientific = pins()
    p = record.checked(scientific['freeze.json'])
    d = record.load(STAGE/'results/study.json')
    proof = record.load(STAGE/'results/audit.json')
    assert proof['status'] == 'PASS' and proof['study_sha256'] == scientific['results/study.json']
    tape, source = record.read_tape(d['tape']), record.source()
    header(d, p, scientific)
    index = next(i for i, row in enumerate(tape['rows']) if row['radius']['accepted'] is not None)
    radius = tape['rows'][index]['radius']
    epsilon = audit.trace_shape(radius, p)
    observations = [tuple(map(Q, v)) for v in source[index]['observations_K']]
    certificate = radius['accepted']
    assert audit.certificate(observations, Q(p['step_W']), Q(p['spacing_s']), 2*epsilon, certificate)
    checks = []
    for label, mutate in [
        ('false-naive-determinant', lambda x: x.update(naive_hankel_determinant=['0', '0'])),
        ('noncontractive-Hankel', lambda x: x['linear'].update(contraction_upper='1')),
        ('optimistic-Hankel-radius', lambda x: x['linear']['radii'].__setitem__(0, '0')),
        ('wrong-Prony-coefficient', lambda x: x['coefficients'].__setitem__(0, ['0', '0'])),
        ('root-zero-boundary', lambda x: x['roots'][0].__setitem__(0, '0')),
        ('unknown-root-stop', lambda x: x['root_stops'].__setitem__(0, 'MEASURED_PRECISION')),
        ('noncontractive-weights', lambda x: x['weight_linear'].update(contraction_upper='1')),
        ('optimistic-weight-radius', lambda x: x['weight_linear']['radii'].__setitem__(0, '0')),
        ('nonpositive-rate', lambda x: x['rates'].__setitem__(0, ['0', '0'])),
        ('forged-residue', lambda x: x['residues'].__setitem__(0, ['0', '0'])),
        ('forged-transfer-numerator', lambda x: x['B'].__setitem__(0, ['0', '0'])),
        ('forged-positive-capacity', lambda x: x['parameters'].__setitem__('Cc', ['1', '1']))]:
        fake = copy.deepcopy(certificate)
        mutate(fake)
        checks.append(refused(label, lambda: audit.certificate(observations, Q(p['step_W']), Q(p['spacing_s']), 2*epsilon, fake)))
    for label, mutate in [
        ('wrong-doubled-error-box', lambda x: x.update(data_box_halfwidth_K=x['epsilon_K'])),
        ('false-parameter-diameter', lambda x: x.update(relative_diameter='0')),
        ('missing-radius-trial', lambda x: x['trials'].pop()),
        ('wrong-accepted-certificate-hash', lambda x: next(v for v in x['trials'] if v['halving_exponent'] == x['halving_exponent']).update(full_result_sha256='0'*64))]:
        fake = copy.deepcopy(radius)
        mutate(fake)
        checks.append(refused(label, lambda: audit.trace_shape(fake, p)))
    for label, mutate in [
        ('physical-validation-promotion', lambda x: x.update(physical_validation=True)),
        ('maximal-precision-promotion', lambda x: x.update(maximal_noise_tolerance_claimed=True)),
        ('statistical-coverage-promotion', lambda x: x.update(statistical_coverage_claimed=True)),
        ('noisy-point-uniqueness', lambda x: x.update(noisy_point_uniqueness_claimed=True)),
        ('native-admission', lambda x: x.update(native_admission=True)),
        ('missing-source-role', lambda x: x['counts'].update(source_cards=1327))]:
        fake = copy.deepcopy(d)
        mutate(fake)
        checks.append(refused(label, lambda: header(fake, p, scientific)))
    value = {'status': 'PASS', 'targeted_forgery_refusals': len(checks), 'checks': checks,
             'complete_audit_reopened': scientific['results/audit.json'], 'positive_source_certificate_rechecked': index,
             'checker_sha256': record.sha(Path(__file__)), 'scientific_pins': scientific,
             'independent_nonexistence_claims_from_refusals': False, 'physical_validation': False}
    target = OUT/'noise-radius-negative.json'
    if check:
        assert target.read_bytes() == record.encoded(value)
    else:
        record.write(target, value)
    print(record.encoded({'status': 'PASS', 'targeted_forgery_refusals': len(checks)}).decode(), end='')


def graph(lineage):
    assert lineage == analyze()[2]
    for key in ['parent_study', 'parent_tape', 'noise_tape', 'shared_arithmetic']:
        value = lineage[key]
        rel = Path(value['path'])
        assert not rel.is_absolute() and '..' not in rel.parts and not (OWNER/rel).is_symlink()
        assert (OWNER/rel).resolve().is_relative_to(OWNER) and record.sha(OWNER/rel) == value['sha256']
    return {'transitive_payloads_reopened': 4, 'source_reading_boxes_reused': 9296}


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    scientific = pins()
    target = OUT/'noise-radius-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    lineage = record.load(OUT/'noise-radius-lineage.json')
    reopened = graph(lineage)
    prefix = 'successors/noise-radius-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('study', prefix+'results/study.json'), ('audit', prefix+'results/audit.json'),
                ('tape', prefix+'results/tape.json.gz'), ('analysis', 'docs/results/2026/11-21/noise-radius-analysis.json'),
                ('lineage', 'docs/results/2026/11-21/noise-radius-lineage.json'), ('parameters', 'docs/results/2026/11-21/noise-radius-parameters.csv')]

    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != UNITS:
            found.append({'code': 'thermal_noise_units_refused', 'path': 'units'})
        return found

    artifacts, checks = [], []
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-06:noise-radius:1.0.0:'+label,
               'project_id': 'AE-06', 'artifact_type': 'ConditionalThermalNoiseRadius',
               'producer_version': 'sha256:'+scientific['freeze.json'], 'payload_schema': 'ae06/noise-radius/'+label+'/1.0.0',
               'payload_path': payload, 'payload_sha256': record.sha(OWNER/payload), 'units': UNITS, 'evidence_class': 'derived',
               'provenance': {'created_at': created, 'producer_revision': 'sha256:'+scientific['freeze.json'],
                              'source_refs': ['urn:sha256:'+lineage['parent_study']['sha256']], 'parent_artifact_ids': []},
               'limitations': ['Uniform doubled reading-error boxes in a known positive three-node constant thermal chain,not physical identification or calibration.',
                               'Sufficient1percent interval diameter conditional on known heat/time/readout gains,placement and zero physical initial rises;no statistical coverage,noisy point uniqueness or maximal noise tolerance.',
                               'Source1328cards and9296reading boxes reused,not new specimens,observations or a fresh synthesis study. Old positive-error refusals and alias results remain immutable.',
                               'Independent preconditioner/root/transfer certificate audit shares dyadic primitives and written algebra. Search/refusal hashes are primary replay evidence,not independent nonexistence proofs.',
                               'Unknown gain,initial state,extra modes,finite heater bandwidth,ambient drift and installed topology remain open. No physical sensor precision requirement or hardware authority.',
                               'FND proves bytes/structure,not scientific truth,downstream admission,publication,installation or laptop merge.']}
        assert not errors(obj), errors(obj)
        path = OUT/('noise-radius-'+label+'.artifact.json')
        if check:
            assert path.read_bytes() == record.encoded(obj)
        else:
            record.write(path, obj)
        artifacts.append({'path': path.name, 'sha256': record.sha(path)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0'*64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['reading_error'] = 'W'
            found = errors(fake)
            assert found
            checks.append({'artifact': label, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    graph_checks = []
    for key in ['parent_tape', 'noise_tape', 'shared_arithmetic']:
        fake = copy.deepcopy(lineage)
        fake[key]['sha256'] = '0'*64
        graph_checks.append(refused(key, lambda: graph(fake)))
    value = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks,
             'structured_tamper_refusals': len(checks), 'source_graph': reopened, 'graph_checks': graph_checks,
             'transitive_refusals': len(graph_checks), 'FND_source_changed': False, 'physical_validation': False}
    if check:
        assert target.read_bytes() == record.encoded(value)
    else:
        record.write(target, value)
    print(record.encoded({'status': 'PASS', 'artifacts': len(artifacts), 'tamper_refusals': len(checks)}).decode(), end='')


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['negative', 'contracts'])
    cli.add_argument('--check', action='store_true')
    args = cli.parse_args()
    globals()[args.mode](args.check)
