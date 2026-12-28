"""Whole-report adversarial checks and unit-bound derived evidence."""
import argparse
import copy
from datetime import datetime, timezone
from pathlib import Path
import sys
OWNER = Path(__file__).resolve().parents[1]
STAGE = OWNER / 'successors/finite-ramp-readout-v1'
OUT = OWNER / 'docs/results/2026/11-19'
sys.path.insert(0, str(STAGE))
sys.path.insert(0, str(OWNER.parent / 'research-contracts/src'))
import records
import audit
FREEZE = '52e4ad96f6ff8c33b4c9186641ad4f243e9c1f7f9408d8c68a8e6af57fa3d804'


def negative(check=False):
    original = records.load(STAGE / 'results/study.json')
    def finite(d):
        return next(r for r in d['rows'] if r['kind'] == 'FINITE_PAIR')
    mutations = [
        ('missing-ramp-slot', lambda d: d['rows'].pop()),
        ('wrong-parent-slot', lambda d: d['rows'][0].update(parent_slot=9999)),
        ('wrong-ramp-card', lambda d: d['rows'][0].update(rise_index=99)),
        ('wrong-candidate-clock', lambda d: d['rows'][0].update(clock_s='1')),
        ('missing-sample', lambda d: finite(d)['differences_K'].pop()),
        ('zero-finite-difference', lambda d: finite(d)['differences_K'].__setitem__(0, ['0', '0'])),
        ('zero-finite-gap', lambda d: finite(d).update(gap_K=['0', '0'])),
        ('finite-noise-promotion', lambda d: finite(d)['noise'].__setitem__(0, 'OVERLAP')),
        ('zero-heat-promotion', lambda d: d['rows'][0]['noise'].__setitem__(0, 'DISJOINT')),
        ('physical-sensor-promotion', lambda d: d.update(physical_noise_or_actuator_bandwidth_identified=True)),
        ('native-model-promotion', lambda d: d.update(native_model_changed_or_admitted=True)),
        ('forged-global-noise-count', lambda d: d['counts']['noise_statuses'].update(DISJOINT=0))]
    audit.verify(original, FREEZE)
    checks = []
    for name, mutate in mutations:
        fake = copy.deepcopy(original)
        mutate(fake)
        assert fake != original
        try:
            audit.verify(fake, FREEZE)
        except (AssertionError, ValueError, KeyError) as error:
            checks.append({'case': name, 'rejected': True, 'exception_type': type(error).__name__})
        else:
            raise AssertionError('forgery accepted:' + name)
    obj = {'status': 'PASS', 'complete_report_corruptions_refused': len(checks), 'checks': checks,
           'checker_sha256': records.sha(Path(__file__)), 'study_sha256': records.sha(STAGE / 'results/study.json')}
    path = OUT / 'ramp-readout-negative.json'
    if check:
        assert path.read_bytes() == records.encoded(obj)
    else:
        records.write(path, obj)
    print({'status': 'PASS', 'complete_report_corruptions_refused': len(checks)})


def contracts(check=False):
    from research_contracts import validate, verify_payloads
    records.checked(FREEZE)
    path = OUT / 'ramp-readout-fnd.json'
    created = records.load(path)['created_at'] if check else datetime.now(timezone.utc).isoformat()
    specs = [('freeze', STAGE / 'freeze.json'), ('source-binding', STAGE / 'source-binding.json'),
             ('study', STAGE / 'results/study.json'), ('audit', STAGE / 'results/audit.json'), ('analysis', OUT / 'ramp-readout-analysis.json')]
    units = {'temperature': 'K', 'sample_difference': 'K', 'time': 's', 'heat': 'W', 'cooling': 'W/K', 'normalized_time': '1'}
    artifacts, checks = [], []
    def errors(obj):
        found = validate(obj, 'artifact', root=OWNER) + verify_payloads(obj, root=OWNER)
        if obj['units'] != units:
            found += [{'code': 'finite_ramp_readout_units', 'path': 'units'}]
        return found
    for name, payload in specs:
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-06:finite-ramp-readout:1.0.0:' + name, 'project_id': 'AE-06',
               'artifact_type': 'FiniteRampReadoutEvidence', 'producer_version': 'sha256:' + FREEZE,
               'payload_schema': 'ae06/finite-ramp-readout/' + name + '/1.0.0', 'payload_path': str(payload.relative_to(OWNER)),
               'payload_sha256': records.sha(payload), 'units': units, 'evidence_class': 'derived',
               'provenance': {'created_at': created, 'producer_revision': 'sha256:' + FREEZE, 'source_refs': ['urn:sha256:' + FREEZE], 'parent_artifact_ids': []},
               'limitations': ['All576exposed cases/2304parent slots expand to6912authored ramp scenarios and27648point-error views;not independent samples or observations.',
                   'Candidate-set clock,finite ramp duration,five exact sample times and0/1e-8/1e-6/1e-4Kbudgets are authored. No calibrated actuator,sensor noise,gain,clock uncertainty or physical error coverage.',
                   'Gap is a maximum over five selected readings,not a continuous peak or optimal experiment. Overlap is existence in the full independent-point box,not proof under physically correlated errors.',
                   'Primary directed state/Taylor-tail enclosures and separate higher-order scalar arithmetic share the written network/series rule and parent analytic continuum proof. No formal or independent physical verification.',
                   'No physical parameter identification,native model admission,full electrothermal/motion equivalence,hardware,publication or operating authority. FND identity does not establish scientific applicability.']}
        assert not errors(obj), errors(obj)
        target = OUT / ('ramp-readout-' + name + '.artifact.json')
        if check:
            assert target.read_bytes() == records.encoded(obj)
        else:
            records.write(target, obj)
        artifacts.append({'path': target.name, 'sha256': records.sha(target)})
        for kind in ['hash', 'producer', 'units']:
            fake = copy.deepcopy(obj)
            if kind == 'hash':
                fake['payload_sha256'] = '0' * 64
            elif kind == 'producer':
                fake['producer_version'] = 'main'
            else:
                fake['units']['sample_difference'] = 'K/s^2'
            found = errors(fake)
            assert found
            checks.append({'artifact': name, 'tamper': kind, 'rejected': True, 'structured_errors': found})
    obj = {'status': 'PASS', 'created_at': created, 'artifacts': artifacts, 'checks': checks, 'structured_tamper_refusals': len(checks),
           'new_observation_dataset_claimed': False, 'physical_validation': False, 'FND_source_changed': False}
    if check:
        assert path.read_bytes() == records.encoded(obj)
    else:
        records.write(path, obj)
    print({'status': 'PASS', 'FND_artifacts': len(artifacts), 'structured_tamper_refusals': len(checks)})


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['negative', 'contracts'])
    p.add_argument('--check', action='store_true')
    args = p.parse_args()
    globals()[args.mode](args.check)
