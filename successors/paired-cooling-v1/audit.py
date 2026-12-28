"""Independent state-determinant and closed-form inverse verification."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from itertools import permutations
import sys
import time
import records


def need(value, reason):
    if not value:
        raise ValueError(reason)


def multiply(a, b):
    out = [Q(0)]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


def forward(core, surface, g, tau, h):
    # M(s)[core,surface,readout]^T=[heat,0,0]^T;readout/heat=g/det(M).
    M = [[[g, core], [-g], [Q(0)]], [[-g], [g+h, surface], [Q(0)]], [[Q(0)], [Q(-1)], [Q(1), tau]]]
    result = [Q(0)]*4
    for order in permutations(range(3)):
        sign = (-1)**sum(order[i] > order[j] for i in range(3) for j in range(i+1, 3))
        term = [Q(sign)]
        for i, col in enumerate(order):
            term = multiply(term, M[i][col])
        for i, value in enumerate(term):
            result[i] += value/g
    return result


def definitions(inputs):
    total = Q(inputs['total_capacity_J_K_exact']); out = []
    for item in inputs['conductance_tau_anchors']:
        for a in inputs['core_fractions_exact']:
            alpha = Q(a); out.append((item['id']+'-a'+a.replace('/', '_'), total*alpha, total*(1-alpha),
                                       Q(item['conductance_W_K_exact']), Q(item['tau_s_exact']), None))
    for item in inputs['collision_controls']:
        core = total*Q(item['core_fraction_exact']); surface = total-core; g = Q(item['conductance_W_K_exact'])
        tau = core/g if item['collision'] == 'Q_double_factor' else core*surface/(g*(core+surface))
        out.append((item['id'], core, surface, g, tau, item['collision']))
    return out


def verify(report, protocol, inputs, freeze, study_sha):
    began = time.monotonic()
    fixed = {'version': records.VERSION, 'status': 'PASS', 'freeze_sha256': freeze,
             'source_binding_sha256': records.sha(records.HERE/'source-binding.json'), 'errors': [],
             'fixed_capacity_split_supplied_to_inverse': False, 'new_measurements': 0, 'new_untouched_empirical_holdout': False,
             'readouts_are_exact_authored_transfer_functions': True, 'physical_parameters_identified': False,
             'robust_noisy_calibration_estimator': False, 'physical_validation': False,
             'full_electrothermal_motion_equivalence': False, 'operating_authority': 'none'}
    need(set(report) == set(fixed)|{'rows', 'counts'}, 'complete report fields')
    for key, value in fixed.items():
        need(type(report[key]) is type(value) and report[key] == value, 'report metadata: '+key)
    need(len(report['rows']) == protocol['cases'] == 224, 'complete matrix')
    designs = []
    for system in definitions(inputs):
        for ratio in inputs['second_cooling_ratios_exact']:
            designs.append((system, ratio, 'clean', Q(0)))
            if Q(ratio) != 1:
                for magnitude in inputs['relative_cubic_perturbations_exact']:
                    for sign in (-1, 1):
                        designs.append((system, ratio, 'authored_coefficient_perturbation', sign*Q(magnitude)))
    need(len(designs) == 224, 'independent complete design')
    counts = Counter(); statuses = Counter()
    for row, (system, ratio, variant, delta) in zip(report['rows'], designs, strict=True):
        identity, core, surface, g, tau, collision = system; h1 = Q(inputs['base_convection_W_K_exact']); h2 = h1*Q(ratio)
        truth = {'core_capacity_J_K_exact': str(core), 'surface_capacity_J_K_exact': str(surface), 'conductance_W_K_exact': str(g),
                 'sensor_tau_s_exact': str(tau), 'core_fraction_exact': str(core/(core+surface))}
        p1 = forward(core, surface, g, tau, h1); p2 = forward(core, surface, g, tau, h2); p2[3] *= 1+delta
        expected = {'system_id': identity, 'cooling_ratio_exact': ratio, 'variant': variant, 'relative_second_cubic_change_exact': str(delta),
                    'collision_control': collision, 'status': 'PASS', 'authored_system': truth, 'h1_W_K_exact': str(h1), 'h2_W_K_exact': str(h2),
                    'first_denominator_coefficients_exact': list(map(str, p1)), 'second_denominator_coefficients_exact': list(map(str, p2))}
        need(set(row) == set(expected)|{'result'}, 'case fields')
        for key, value in expected.items():
            need(type(row[key]) is type(value) and row[key] == value, 'state-determinant/input identity: '+key)
        counts['state_equation_determinants'] += 2; counts['authored_transfer_coefficients'] += 8
        if delta:
            need(p1[3] != p2[3], 'perturbed shared cubic identity')
            result = {'status': 'PAIR_OUTSIDE_MODEL', 'reason': 'SHARED_CUBIC_COEFFICIENT_MISMATCH', 'parameters': None, 'certificate': None}
            counts['authored_perturbation_refusals'] += 1
        elif h1 == h2:
            need(p1 == p2, 'repeated condition transfer')
            result = {'status': 'INSUFFICIENT_DISTINCT_COOLING', 'reason': 'ONE_CONDITION_REPEATED', 'parameters': None, 'certificate': None}
            counts['same_condition_controls'] += 1
        else:
            # Eliminate tau without polynomial GCD or primary inverse code.
            q1, q2 = (p2[1]-p1[1])/(h2-h1), (p2[2]-p1[2])/(h2-h1)
            C = p1[1]-h1*q1; r1 = p1[2]-h1*q2; B = r1-C*q1
            need(B < 0, 'negative nondegeneracy')
            solved_tau = (p1[3]-C*q2)/B; k = q1-solved_tau; A = r1-solved_tau*C
            solved_surface = A/k; solved_core = C-solved_surface; solved_g = solved_core/k
            need((solved_core, solved_surface, solved_g, solved_tau) == (core, surface, g, tau), 'independent exact four-parameter inverse')
            need(min(solved_core, solved_surface, solved_g, solved_tau) > 0, 'positive inverse')
            need(B == -core*core/g, 'negative core-squared identity')
            q = [Q(1), q1, q2]; r = [C, r1, p1[3]]; factor = [Q(1), solved_tau]
            need(multiply(factor, [Q(1), k]) == q and multiply(factor, [C, A]) == r, 'independent exact common-factor divisions')
            need(k != A/C, 'nonprobe factors are distinct')
            need(forward(solved_core, solved_surface, solved_g, solved_tau, h1) == p1 and forward(solved_core, solved_surface, solved_g, solved_tau, h2) == p2, 'complete inverse roundtrip')
            certificate = {'difference_Q_coefficients_exact': list(map(str, q)), 'zero_cooling_R_coefficients_exact': list(map(str, r)),
                           'common_factor_coefficients_exact': list(map(str, factor)), 'Q_quotient_exact': ['1', str(k)],
                           'R_quotient_exact': [str(C), str(A)], 'Q_remainder_exact': [], 'R_remainder_exact': [],
                           'negative_nondegeneracy_B_exact': str(B), 'negative_core_squared_over_g_exact': str(-core*core/g),
                           'cooling_difference_amplification_exact': str((h1+h2)/abs(h2-h1)),
                           'tau_numerator_cancellation_indicator_exact': str((p1[3]+abs(C*q2))/abs(p1[3]-C*q2)),
                           'tau_denominator_cancellation_indicator_exact': str((abs(r1)+abs(C*q1))/abs(B))}
            result = {'status': 'EXACT_MODEL_UNIQUE', 'reason': None, 'parameters': truth, 'certificate': certificate}
            counts['exact_four_parameter_inverses'] += 1; counts['linear_factor_divisions'] += 2
            counts['roundtrip_coefficients'] += 8; counts['nondegeneracy_certificates'] += 1; counts['amplification_diagnostics'] += 3
            if collision is not None:
                need(q1*q1 == 4*q2 if collision == 'Q_double_factor' else r1*r1 == 4*C*p1[3], 'repeated-factor control')
                counts['repeated_factor_inverses'] += 1
        need(row['result'] == result, 'inverse certificate/status and null-admission semantics')
        statuses[result['status']] += 1; counts['cases'] += 1
        need(time.monotonic()-began <= protocol['phase_wall_seconds'], '300s independent cap')
    need(report['counts'] == {'systems': 14, 'cases': 224, 'inverse_statuses': dict(statuses)}, 'complete summary')
    return {'version': records.VERSION, 'status': 'PASS', 'freeze_sha256': freeze, 'study_sha256': study_sha,
            'counts': dict(counts), 'inverse_statuses': dict(statuses), 'primary_inverse_polynomial_or_design_modules_imported': False,
            'shared_written_state_equations_and_authored_inputs': True, 'formal_proof_assistant': False,
            'physical_parameters_identified': False, 'physical_validation': False, 'operating_authority': 'none'}


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('capture', 'replay'))
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256', required=True); parser.add_argument('--audit-sha256')
    args = parser.parse_args(); protocol = records.checked(args.freeze_sha256); study = records.HERE/'results/study.json'; target = records.HERE/'results/audit.json'
    need(records.sha(study) == args.study_sha256, 'external study pin'); need(args.mode != 'capture' or not target.exists(), 'preserve first audit')
    if args.mode == 'replay':
        need(records.sha(target) == args.audit_sha256, 'external audit pin')
    result = verify(records.load(study), protocol, records.load(records.HERE/'inputs.json'), args.freeze_sha256, args.study_sha256)
    need(not {'kernel', 'poly', 'design', 'study'}.intersection(sys.modules), 'primary numerical imports')
    if args.mode == 'capture':
        records.write(target, result)
    else:
        need(records.encoded(result) == target.read_bytes(), 'byte-exact audit replay mismatch')
    print({'mode': args.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': records.sha(target)})


if __name__ == '__main__':
    main()
