"""Frozen finite-error common-scale obstruction matrix, with old results retained."""
import argparse
from collections import Counter
import json
import time
import kernel
import record


def run(pin, mode):
    p = record.checked(pin)
    began = time.monotonic()
    source, noise = record.source()
    rows = []
    for old, previous in zip(source, noise, strict=True):
        rows.append(kernel.card(old, previous, p))
        assert time.monotonic()-began < p['phase_wall_seconds']
    counts = {'source_cards': len(rows), 'fixed_roles': 2*len(rows), 'probe_witnesses': len(rows),
              'fixed_statuses': dict(Counter(v['status'] for row in rows for v in row['fixed']))}
    return {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': pin, 'parent_pins': record.PINS,
            'counts': counts, 'tape': record.tape({'rows': rows}, mode), 'relative_diameter_target': p['relative_diameter'],
            'one_direction_necessary_bound_only': True, 'old_sufficient_radii_retained': True,
            'point_estimation_impossibility_claimed': False, 'maximum_true_noise_tolerance_identified': False,
            'new_forward_synthesis': False, 'new_measurements': 0, 'physical_validation': False, 'native_admission': False,
            'operating_authority': 'none', 'limits': p['limits']}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256')
    args = cli.parse_args()
    value = run(args.freeze_sha256, args.mode)
    path = record.HERE/'results/study.json'
    if args.mode == 'capture':
        record.write(path, value)
    else:
        assert record.sha(path) == args.study_sha256 and path.read_bytes() == record.encoded(value)
    print(json.dumps({'status': 'PASS', 'counts': value['counts'], 'study_sha256': record.sha(path)}))
