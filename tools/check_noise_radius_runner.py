"""T2 invented controls: spawned replay workers equal frozen serial functions."""
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction as Q
import json
import multiprocessing
from replay_noise_radius import card
import record


def main():
    p = record.load(record.HERE/'protocol.json')
    old_p = record.load(record.PARENT/'protocol.json')
    values = tuple(map(Q, [2, 3, 1, 1, 1, 1]))
    source = record.legacy_auditor().independent_readings(values, old_p)
    tasks = []
    for i, offset in enumerate([Q(0), Q(3)]):
        old = {'parameters': dict(zip(record.NAMES, map(str, values))),
               'observations_K': [[str(a+offset), str(b+offset)] for a, b in source]}
        tasks.append((i, old, p))
    expected = list(map(card, tasks))
    with ProcessPoolExecutor(max_workers=2, mp_context=multiprocessing.get_context('spawn')) as pool:
        actual = list(pool.map(card, tasks))
    assert actual == expected
    assert all(v['radius']['status'] == 'CERTIFIED_POSITIVE_UNIFORM_RADIUS' for v in actual)
    print(json.dumps({'status': 'PASS', 'tier': 'T2 invented thermal controls', 'controls': 2,
                      'spawned_workers': 2, 'canonical_worker_rows_equal_serial_frozen_functions': True,
                      'real_source_census_or_scientific_capture_executed': False}))


if __name__ == '__main__':
    main()
