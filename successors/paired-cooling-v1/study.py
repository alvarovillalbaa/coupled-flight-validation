"""Exclusive complete paired-transfer capture and exact replay."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import records
import design
import kernel


def run(inputs, protocol, freeze):
    began = time.monotonic(); rows = []; errors = []
    for system, ratio, variant, delta in design.cases(inputs):
        h1 = system['h']; h2 = h1*Q(ratio)
        identity = {'system_id': system['id'], 'cooling_ratio_exact': ratio, 'variant': variant,
                    'relative_second_cubic_change_exact': str(delta), 'collision_control': system['collision']}
        truth = {'core_capacity_J_K_exact': str(system['core']), 'surface_capacity_J_K_exact': str(system['surface']),
                 'conductance_W_K_exact': str(system['g']), 'sensor_tau_s_exact': str(system['tau']),
                 'core_fraction_exact': str(system['core']/(system['core']+system['surface']))}
        try:
            args = [system[k] for k in ('core', 'surface', 'g', 'tau')]
            p1 = kernel.transfer(*args, h1); p2 = kernel.transfer(*args, h2); p2[3] *= 1+delta
            result = kernel.recover(h1, p1, h2, p2)
            expected = 'PAIR_OUTSIDE_MODEL' if delta else 'INSUFFICIENT_DISTINCT_COOLING' if h1 == h2 else 'EXACT_MODEL_UNIQUE'
            if result['status'] != expected or expected == 'EXACT_MODEL_UNIQUE' and result['parameters'] != truth:
                raise ValueError('registered recovery/control gate')
            rows.append(dict(identity, status='PASS', authored_system=truth, h1_W_K_exact=str(h1), h2_W_K_exact=str(h2),
                             first_denominator_coefficients_exact=list(map(str, p1)), second_denominator_coefficients_exact=list(map(str, p2)), result=result))
        except ValueError as exc:
            row = dict(identity, status='RETAINED_FAILURE', reason=str(exc)); rows.append(row); errors.append(row)
        if time.monotonic()-began > protocol['phase_wall_seconds']:
            raise ValueError('300s primary cap')
    return {'version': records.VERSION, 'status': 'PASS' if not errors and len(rows) == 224 else 'FAIL', 'freeze_sha256': freeze,
            'source_binding_sha256': records.sha(records.HERE/'source-binding.json'), 'rows': rows, 'errors': errors,
            'counts': {'systems': len(design.systems(inputs)), 'cases': len(rows),
                       'inverse_statuses': dict(Counter(r['result']['status'] for r in rows if r['status'] == 'PASS'))},
            'fixed_capacity_split_supplied_to_inverse': False, 'new_measurements': 0, 'new_untouched_empirical_holdout': False,
            'readouts_are_exact_authored_transfer_functions': True, 'physical_parameters_identified': False,
            'robust_noisy_calibration_estimator': False, 'physical_validation': False,
            'full_electrothermal_motion_equivalence': False, 'operating_authority': 'none'}


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('capture', 'replay'))
    parser.add_argument('--freeze-sha256', required=True); parser.add_argument('--study-sha256'); args = parser.parse_args()
    protocol = records.checked(args.freeze_sha256); path = records.HERE/'results/study.json'
    if args.mode == 'capture' and path.exists():
        raise ValueError('preserve first capture')
    if args.mode == 'replay' and records.sha(path) != args.study_sha256:
        raise ValueError('external study mismatch')
    result = run(records.load(records.HERE/'inputs.json'), protocol, args.freeze_sha256); records.checked(args.freeze_sha256)
    if args.mode == 'capture':
        records.write(path, result)
    elif records.encoded(result) != path.read_bytes():
        raise ValueError('byte-exact study replay mismatch')
    print({'mode': args.mode, 'status': result['status'], 'counts': result['counts'], 'sha256': records.sha(path)})
    if result['status'] != 'PASS':
        raise SystemExit(1)


if __name__ == '__main__':
    main()
