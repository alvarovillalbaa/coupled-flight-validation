"""Twelve full-report algebraic refusals and six FND artifact admissions."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import sys

OWNER = Path(__file__).resolve().parents[1]; OUT = OWNER/'docs/results/2026/11-19'; STAGE = OWNER/'successors/paired-cooling-v1'
sys.path.insert(0, str(STAGE)); import records; import audit
from analyze_paired_cooling import FREEZE, STUDY, AUDIT


def save_or_check(name, value, check):
    if check:
        assert (OUT/name).read_bytes() == records.encoded(value), name
    else:
        records.write(OUT/name, value)


def negative(check):
    protocol = records.checked(FREEZE); inputs = records.load(STAGE/'inputs.json')
    assert records.sha(STAGE/'results/study.json') == STUDY and records.sha(STAGE/'results/audit.json') == AUDIT
    report = records.load(STAGE/'results/study.json'); checks = []
    def selected(r, status):
        return next(row for row in r['rows'] if row['result']['status'] == status)
    def variant(name, change):
        forged = deepcopy(report); change(forged)
        try:
            audit.verify(forged, protocol, inputs, FREEZE, STUDY)
        except ValueError as exc:
            checks.append({'mutation': name, 'rejected': True, 'reason': str(exc)})
        else:
            raise AssertionError('forged complete report accepted: '+name)
    variant('case_removed', lambda r: r['rows'].pop())
    variant('source_binding_forged', lambda r: r.__setitem__('source_binding_sha256', '0'*64))
    variant('physical_identification_promoted', lambda r: r.__setitem__('physical_parameters_identified', True))
    variant('fixed_split_silently_supplied', lambda r: r.__setitem__('fixed_capacity_split_supplied_to_inverse', True))
    variant('source_transfer_coefficient_changed', lambda r: r['rows'][0]['first_denominator_coefficients_exact'].__setitem__(1, '0'))
    variant('core_capacity_changed', lambda r: r['rows'][0]['result']['parameters'].__setitem__('core_capacity_J_K_exact', '1'))
    variant('sensor_time_changed', lambda r: r['rows'][0]['result']['parameters'].__setitem__('sensor_tau_s_exact', '1'))
    variant('shared_factor_changed', lambda r: r['rows'][0]['result']['certificate'].__setitem__('common_factor_coefficients_exact', ['1', '999']))
    variant('quotient_changed', lambda r: r['rows'][0]['result']['certificate'].__setitem__('Q_quotient_exact', ['1', '999']))
    variant('negative_nondegeneracy_erased', lambda r: r['rows'][0]['result']['certificate'].__setitem__('negative_nondegeneracy_B_exact', '0'))
    variant('repeated_condition_given_parameters', lambda r: selected(r, 'INSUFFICIENT_DISTINCT_COOLING')['result'].__setitem__('parameters', {}))
    variant('perturbed_pair_given_parameters', lambda r: selected(r, 'PAIR_OUTSIDE_MODEL')['result'].__setitem__('parameters', {}))
    assert not {'kernel', 'poly', 'design', 'study'}.intersection(sys.modules)
    save_or_check('paired-cooling-negative-reports.json', {'status': 'PASS', 'complete_report_tamper_rejections': len(checks),
                  'checks': checks, 'source_sha256': records.sha(Path(__file__)), 'primary_numerical_modules_imported': False,
                  'scope': 'Twelve specific complete-report mutations passed to the independent state-equation/direct-inverse verifier;not exhaustive or formal.'}, check)
    print({'status': 'PASS', 'complete_report_tamper_rejections': len(checks)})


def contracts(check):
    records.checked(FREEZE); sys.path.insert(0, str(OWNER.parent/'research-contracts/src'))
    from research_contracts import validate, verify_payloads
    envelopes = []; controls = []
    for role, path in [('freeze', STAGE/'freeze.json'), ('source-binding', STAGE/'source-binding.json'), ('inputs', STAGE/'inputs.json'),
                       ('study', STAGE/'results/study.json'), ('audit', STAGE/'results/audit.json'), ('analysis', OUT/'paired-cooling-analysis.json')]:
        name = 'paired-cooling-'+role+'.artifact.json'; created = records.load(OUT/name)['provenance']['created_at'] if check else datetime.now(timezone.utc).isoformat()
        obj = {'schema_version': '0.1.0', 'artifact_id': 'AE-06:paired-cooling:1.0.0:'+role, 'artifact_type': 'ExactPairedCooling'+role.title(),
               'project_id': 'AE-06', 'producer_version': 'sha256:'+FREEZE, 'evidence_class': 'derived', 'payload_path': str(path.relative_to(OWNER)),
               'payload_sha256': records.sha(path), 'payload_schema': 'ae06/paired-cooling-'+role+'/1.0.0',
               'units': {'heat': 'W', 'temperature_rise': 'K', 'capacity': 'J/K', 'conductance_and_cooling': 'W/K', 'sensor_time': 's'},
               'provenance': {'created_at': created, 'producer_revision': 'sha256:'+FREEZE,
                              'source_refs': ['urn:sha256:'+FREEZE, 'urn:sha256:'+STUDY, 'urn:sha256:'+AUDIT],
                              'parent_artifact_ids': [] if role == 'freeze' else ['AE-06:paired-cooling:1.0.0:freeze']},
               'limitations': ['Exact prescribed-heat,two-store,unit-gain nonloading first-order-sensor topology with shared positive parameters and known distinct constant cooling. No fixed capacity split is given to recovery.',
                               'Authored transfer coefficients and interventions,not sensor records or physical parameter estimates. Full exact transfer knowledge is a mathematical premise,not a consequence of a finite sampled trace.',
                               'Same cooling remains uninformative. Independently perturbed leading coefficients violate an exact shared identity;their refusal does not disprove a noisy physical system or supply robust calibration.',
                               'Difference and cancellation indicators are algebraic operation diagnostics,not full inverse condition numbers,confidence intervals or physical uncertainty coverage.',
                               'Unknown heat/gain,initial state,sensor loading,multiple response modes,changed conditions,clock error and full electrothermal/motion feedback require different models and evidence.',
                               'Independent exact determinant/direct-inverse checks share the written state equations and authored matrix. FND checks structure/raw integrity,not physics. No new observation,physical calibration,source export,fresh installation,hardware or operating authority.']}
        assert not validate(obj, 'artifact', root=OWNER), validate(obj, 'artifact', root=OWNER)
        assert not verify_payloads(obj, root=OWNER)
        save_or_check(name, obj, check); envelopes.append({'role': role, 'path': name, 'sha256': records.sha(OUT/name)})
        for key, value in [('payload_sha256', '0'*64), ('payload_path', '../escape.json'), ('schema_version', '99')]:
            forged = deepcopy(obj); forged[key] = value; errors = validate(forged, 'artifact', root=OWNER)
            assert errors; controls.append({'role': role, 'mutation': key, 'rejected': True, 'errors': errors})
    save_or_check('paired-cooling-fnd.json', {'status': 'PASS', 'envelopes': envelopes, 'tamper_rejections': len(controls),
                  'checks': controls, 'FND_source_changed': False, 'physical_validation': False, 'operating_authority': 'none'}, check)
    print({'status': 'PASS', 'envelopes': len(envelopes), 'tamper_rejections': len(controls)})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('negative', 'contracts')); parser.add_argument('--check', action='store_true'); args = parser.parse_args()
    if args.mode == 'negative':
        negative(args.check)
    else:
        contracts(args.check)
