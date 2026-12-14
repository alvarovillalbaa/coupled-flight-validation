"""Certificate mutation refusals and typed artifact interchange, without installs."""
import argparse
import copy
from datetime import datetime, timezone
from fractions import Fraction as Q
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER/'successors/scale-obstruction-v1'
OUT = OWNER/'docs/results/2026/11-22'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
import record
import audit
from analyze_scale_obstruction import pins, analyze

UNITS = {'reading_error': 'K', 'temperature_rise': 'K', 'time': 's', 'actual_heat': 'W',
         'capacity': 'J/K', 'conductance': 'W/K', 'scale': '1', 'relative_diameter': '1'}


def refused(label, call):
    try:
        call()
    except (AssertionError, ValueError, ArithmeticError, KeyError, IndexError, TypeError) as exc:
        return {'case': label, 'rejected': True, 'structured_errors': [{'code': 'thermal_scale_certificate_refused', 'message': str(exc)}]}
    raise AssertionError('forgery admitted: '+label)


def negative(check=False):
    scientific = pins()
    p = record.checked(scientific['freeze.json'])
    study = record.load(STAGE/'results/study.json')
    tape = record.read_tape(study['tape'])
    cards, noise = record.source()
    positive = audit.evaluate(study, tape, cards, noise, p, scientific['freeze.json'])
    assert positive['counts'] == study['counts']
    index = next(i for i, r in enumerate(tape['rows']) if any(v['status'] == 'REFUTED_UNIFORM_PARAMETER_BOX' for v in r['fixed']))
    old, previous, row = cards[index], noise[index], tape['rows'][index]
    checks = []
    for label, mutate in [
        ('forged-reading-hash', lambda x: x.update(source_observations_sha256='0'*64)),
        ('forged-parameter-hash', lambda x: x.update(source_parameters_sha256='0'*64)),
        ('negative-barrier', lambda x: x['necessary_barrier_interval_K'].__setitem__(0, '-1')),
        ('optimistic-barrier', lambda x: x['necessary_barrier_interval_K'].__setitem__(1, '0')),
        ('changed-old-sufficient-radius', lambda x: x.update(old_sufficient_radius_K='1')),
        ('old-refusal-promotion', lambda x: x.update(old_positive_error_refusals_preserved=False)),
        ('missing-fixed-role', lambda x: x['fixed'].pop()),
        ('unknown-fixed-status', lambda x: x['fixed'][0].update(status='IDENTIFIED')),
        ('wrong-budget', lambda x: x['fixed'][0].update(epsilon_K='1')),
        ('wrong-scale-cap', lambda x: x['fixed'][0].update(interval_scale_cap='1')),
        ('strict-threshold-equality', lambda x: x['probe'].update(scale='101/100')),
        ('missing-center', lambda x: x['probe']['centers_K'].pop()),
        ('false-literal-center', lambda x: x['probe']['centers_K'].__setitem__(6, '0')),
        ('zero-radius', lambda x: x['probe']['cover_radii_K'].__setitem__(6, '0')),
        ('false-maximum-residual', lambda x: x['probe'].update(maximum_residual_bound_K='0')),
        ('false-parameter-separation', lambda x: x['probe'].update(minimum_relative_diameter='0')),
        ('fixed-h-prior-silently-added', lambda x: x['probe']['alternative_parameters'].update(h=old['parameters']['h'])),
        ('nonpositive-alternative-capacity', lambda x: x['probe']['alternative_parameters'].update(Cm='0')),
        ('unknown-probe-status', lambda x: x['probe'].update(status='NUMERICALLY_UNRESOLVED')),
        ('wrong-source-index', lambda x: x.update(parameter_index=-1))]:
        fake = copy.deepcopy(row)
        mutate(fake)
        checks.append(refused(label, lambda: audit.one(old, previous, fake, p)))
    for label, mutate in [
        ('physical-validation', lambda x: x.update(physical_validation=True)),
        ('point-estimation-impossibility', lambda x: x.update(point_estimation_impossibility_claimed=True)),
        ('maximal-noise-tolerance', lambda x: x.update(maximum_true_noise_tolerance_identified=True)),
        ('new-forward-synthesis', lambda x: x.update(new_forward_synthesis=True)),
        ('native-admission', lambda x: x.update(native_admission=True)),
        ('necessary-becomes-sufficient', lambda x: x.update(one_direction_necessary_bound_only=False)),
        ('wrong-cohort-count', lambda x: x['counts'].update(source_cards=1327)),
        ('wrong-parent-pin', lambda x: x['parent_pins'].update({'results/study.json': '0'*64})),
        ('erased-limits', lambda x: x.update(limits=[]))]:
        fake = copy.deepcopy(study)
        mutate(fake)
        checks.append(refused(label, lambda: audit.evaluate(fake, tape, cards, noise, p, scientific['freeze.json'])))
    short = {'rows': tape['rows'][:-1]}
    checks.append(refused('missing-source-role', lambda: audit.evaluate(study, short, cards, noise, p, scientific['freeze.json'])))
    value = {'status': 'PASS', 'targeted_refusals': len(checks), 'checks': checks,
             'positive_complete_domain_audit_recomputed': True, 'source_and_numeric_records_reused_in_memory': True,
             'row_mutation_cases': 20, 'whole_record_mutation_cases': 10, 'checker_sha256': record.sha(Path(__file__)),
             'scientific_pins': scientific, 'new_nonexistence_claims_from_checker_refusals': False, 'physical_validation': False}
    target = OUT/'scale-obstruction-negative.json'
    if check:
        assert target.read_bytes() == record.encoded(value)
    else:
        record.write(target, value)
    print(record.encoded({'status': 'PASS', 'targeted_refusals': len(checks)}).decode(), end='')


def graph(lineage):
    assert lineage == analyze()[2]
    for binding in lineage['bindings'].values():
        assert record.sha(record.child(OWNER, binding['path'])) == binding['sha256']
    return {'transitive_payloads_reopened': len(lineage['bindings']), 'old_reading_boxes_reused': 9296}


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    scientific = pins()
    target = OUT/'scale-obstruction-fnd.json'
    created = record.load(target)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    lineage = record.load(OUT/'scale-obstruction-lineage.json')
    reopened = graph(lineage)
    prefix = 'successors/scale-obstruction-v1/'
    payloads = [('freeze', prefix+'freeze.json'), ('protocol', prefix+'protocol.json'), ('study', prefix+'results/study.json'),
                ('audit', prefix+'results/audit.json'), ('tape', prefix+'results/tape.json.gz'),
                ('analysis', 'docs/results/2026/11-22/scale-obstruction-analysis.json'),
                ('lineage', 'docs/results/2026/11-22/scale-obstruction-lineage.json'),
                ('centers', 'docs/results/2026/11-22/scale-obstruction-centers.csv.gz')]

    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER)+verify_payloads(obj, root=OWNER)
        if obj['units'] != UNITS:
            found.append({'code': 'thermal_scale_units_refused', 'path': 'units'})
        return found

    artifacts, checks = [], []
    for label, payload in payloads:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-06:scale-obstruction:1.0.0:'+label,
               'project_id': 'AE-06', 'artifact_type': 'ThermalParameterBoxObstruction',
               'producer_version': 'sha256:'+scientific['freeze.json'], 'payload_schema': 'ae06/scale-obstruction/'+label+'/1.0.0',
               'payload_path': payload, 'payload_sha256': record.sha(OWNER/payload), 'units': UNITS, 'evidence_class': 'derived',
               'provenance': {'created_at': created, 'producer_revision': 'sha256:'+scientific['freeze.json'],
                              'source_refs': ['urn:sha256:'+lineage['bindings']['parent_study']['sha256']], 'parent_artifact_ids': []},
               'limitations': ['Known positive three-node constant thermal chain and calibrated heat/time/readout; zero physical initial rises, no independently fixed parameter prior.',
                               'Strict common-center witnesses refute a uniform 1percent parameter-box diameter; not point-estimator error or failure at every observation.',
                               'One-direction necessary noise barrier, not maximum true noise tolerance or a calibrated sensor requirement. Old sufficient radii and numerical refusals retained.',
                               '1328 exposed source cards and9296 old reading boxes reused, no new independent specimens or physical observations. No new signed forward synthesis.',
                               'Separate C,L and endpoint audit shares Fraction, source admission, records and written algebra; no independent arithmetic library, formal proof assistant or human review.',
                               'FND checks bytes and structure, not scientific truth, physical validation, downstream admission, installation, publication, hardware authority or laptop merge.']}
        assert not errors(obj), errors(obj)
        path = OUT/('scale-obstruction-'+label+'.artifact.json')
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
    for key in ['parent_tape', 'finite_tape', 'new_tape']:
        fake = copy.deepcopy(lineage)
        fake['bindings'][key]['sha256'] = '0'*64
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
