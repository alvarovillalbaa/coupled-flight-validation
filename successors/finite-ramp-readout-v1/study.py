"""All parent slots, finite ramps and authored finite-vector error boxes."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import time
import model
import records


def run(pin):
    protocol = records.checked(pin)
    inp = records.load(records.HERE / 'inputs.json')
    parent = records.parent()
    frames = {c['case_id']: c for c in parent['source_cases']}
    rows = []
    identities = trajectories = 0
    began = time.monotonic()
    for index, source in enumerate(parent['slots']):
        frame = frames[source['case_id']]
        candidates = [records.parameters(p) for p in frame['candidates']]
        h0, h1, heat = map(Q, [source['cooling_before_W_K'], source['cooling_after_W_K'], source['heat_W']])
        tau = model.clock(candidates, h0, h1)
        for ri, rise in enumerate(inp['ramp_durations_reference_units']):
            diffs = None
            if h0 == h1:
                kind, gap = 'NO_PAIR_REPEAT', None
            elif heat == 0:
                kind, gap = 'ZERO_HEAT_ALIAS', [Q(0), Q(0)]
            elif frame['parent_inverse_status'] == 'CONTINUUM':
                assert frame['complete_time_varying_output_alias']
                kind, gap = 'CONTINUUM_ALIAS', [Q(0), Q(0)]
            else:
                assert frame['parent_inverse_status'] == 'TWO_CANDIDATES'
                kind = 'FINITE_PAIR'
                diffs, energy = model.difference(candidates, h0, h1, tau, Q(rise), heat)
                identities += energy
                trajectories += 2
                gap = model.gap(diffs)
            rows.append({'parent_slot': index, 'rise_index': ri, 'clock_s': tau, 'kind': kind,
                         'differences_K': diffs, 'gap_K': gap, 'noise': model.noise(gap, inp['absolute_readout_error_K'])})
        if time.monotonic() - began > protocol['phase_wall_seconds']:
            raise ValueError('phase wall cap')
        if index and index % 256 == 0:
            print({'parent_slots_completed': index, 'elapsed_s': round(time.monotonic() - began, 2)}, flush=True)
    counts = {'source_cases': len(frames), 'parent_slots': len(parent['slots']), 'ramp_slots': len(rows),
              'slot_kinds': dict(Counter(r['kind'] for r in rows)), 'noise_views': len(rows) * len(inp['absolute_readout_error_K']),
              'noise_statuses': dict(Counter(v for r in rows for v in r['noise'])),
              'numerical_trajectories': trajectories, 'stored_sample_differences': sum(len(r['differences_K'] or []) for r in rows),
              'exact_generator_energy_identities': identities}
    assert counts['source_cases'] == inp['source_cases'] and counts['parent_slots'] == inp['parent_slots'] and len(rows) == inp['ramp_slots']
    return {'version': records.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'source_binding_sha256': records.sha(records.HERE / 'source-binding.json'),
            'parent_study_sha256': records.sha(records.PARENT / 'results/study.json'), 'parent_audit_sha256': records.sha(records.PARENT / 'results/audit.json'),
            'counts': counts, 'rows': rows, 'new_measurements': 0, 'physical_parameters_identified': False,
            'physical_noise_or_actuator_bandwidth_identified': False, 'physical_validation': False,
            'native_model_changed_or_admitted': False, 'full_electrothermal_motion_equivalence': False,
            'parent_arbitrary_cooling_alias_proof_reused': True, 'operating_authority': 'none'}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256')
    args = p.parse_args()
    path = records.HERE / 'results/study.json'
    if args.mode == 'capture' and path.exists():
        raise ValueError('preserve first capture')
    if args.mode == 'replay' and records.sha(path) != args.study_sha256:
        raise ValueError('external study pin')
    obj = run(args.freeze_sha256)
    if args.mode == 'capture':
        records.write(path, obj)
    elif path.read_bytes() != records.encoded(obj):
        raise ValueError('exact study replay')
    print({'status': 'PASS', 'mode': args.mode, 'sha256': records.sha(path), 'counts': obj['counts']})
