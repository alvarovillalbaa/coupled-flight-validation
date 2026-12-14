"""Independent scalar-cubic higher-order half-step readout reconstruction."""
import argparse
from collections import Counter
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
import records


def decimal(q):
    q = F(q)
    return D(q.numerator) / D(q.denominator)


def reference_clock(candidates, h0, h1):
    bounds = []
    for p in candidates:
        Cc, Cs, Cm, k, g = [p[n] for n in ['Cc', 'Cs', 'Cm', 'k', 'g']]
        bounds.extend([F(2) * k / Cc + h0 / Cc, (2 * k + 2 * g + max(h0, h1)) / Cs, 2 * g / Cm])
    return min(1 / b for b in bounds)


def scalar_trajectory(p, h0, h1, clock, rise):
    Cc, Cs, Cm, k, g = [p[n] for n in ['Cc', 'Cs', 'Cm', 'k', 'g']]
    x, y = Cc / k, Cm / g
    v, u, total = x * y, x + y, Cc + Cs + Cm
    A = Cs * u + x * Cm + y * Cc
    z = [D(1), D(0), D(0)]
    result = []
    dt = D(1) / 16
    for step in range(32):
        now = F(step, 16)
        beta = (h1 - h0) / rise if now < rise else F(0)
        h = h0 + beta * now if now < rise else h1
        c2 = clock * (A + h * v) / (Cs * v)
        c1 = clock**2 * (total + h * u) / (Cs * v) + clock * beta / Cs
        c0 = clock**3 * h / (Cs * v) + clock**2 * x * beta / (Cs * v)
        slopes = [clock**3 * beta / (Cs * v), clock**2 * beta * u / (Cs * v), clock * beta / Cs]
        cc = list(map(decimal, [c0, c1, c2]))
        slopes = list(map(decimal, slopes))
        forcing = decimal(clock**3 * h0 / (Cs * v))
        coefficients = [z]
        earlier = [D(0)] * 3
        current = z
        for n in range(40):
            last = -sum(c * a for c, a in zip(cc, current)) - sum(c * a for c, a in zip(slopes, earlier))
            if n == 0:
                last += forcing
            following = [current[1] / (n + 1), current[2] / (n + 1), last / (n + 1)]
            coefficients.append(following)
            earlier, current = current, following
        z = []
        for j in range(3):
            value = coefficients[-1][j]
            for row in reversed(coefficients[:-1]):
                value = value * dt + row[j]
            z.append(value)
        if step + 1 in [2, 4, 8, 16, 32]:
            result.append(z[0])
    return result


def check_noise(gap, allowances):
    if gap is None:
        return ['NO_PAIR'] * len(allowances)
    a, b = map(F, gap)
    return ['DISJOINT' if a > 2 * F(e) else 'OVERLAP' if b <= 2 * F(e) else 'UNRESOLVED_ARITHMETIC' for e in allowances]


def verify(s, pin):
    records.checked(pin)
    inp = records.load(records.HERE / 'inputs.json')
    parent = records.parent()
    frames = {c['case_id']: c for c in parent['source_cases']}
    assert s['version'] == records.VERSION and s['status'] == 'PASS' and s['freeze_sha256'] == pin
    assert len(s['rows']) == 6912 and s['new_measurements'] == 0 and s['operating_authority'] == 'none'
    assert all(s[k] is False for k in ['physical_parameters_identified', 'physical_noise_or_actuator_bandwidth_identified', 'physical_validation', 'native_model_changed_or_admitted', 'full_electrothermal_motion_equivalence'])
    assert s['parent_arbitrary_cooling_alias_proof_reused']
    checked = trajectories = 0
    for n, r in enumerate(s['rows']):
        assert set(r) == {'parent_slot', 'rise_index', 'clock_s', 'kind', 'differences_K', 'gap_K', 'noise'}
        assert (r['parent_slot'], r['rise_index']) == (n // 3, n % 3)
    with localcontext() as ctx:
        ctx.prec = 100
        for n, r in enumerate(s['rows']):
            source = parent['slots'][n // 3]
            frame = frames[source['case_id']]
            ps = [records.parameters(p) for p in frame['candidates']]
            h0, h1, heat = map(F, [source['cooling_before_W_K'], source['cooling_after_W_K'], source['heat_W']])
            tau = reference_clock(ps, h0, h1)
            assert F(r['clock_s']) == tau
            rise = F(inp['ramp_durations_reference_units'][n % 3])
            if h0 == h1:
                assert len(ps) == 1 and r['kind'] == 'NO_PAIR_REPEAT' and r['differences_K'] is None and r['gap_K'] is None
            elif not heat:
                assert r['kind'] == 'ZERO_HEAT_ALIAS' and r['differences_K'] is None and list(map(F, r['gap_K'])) == [0, 0]
            elif frame['parent_inverse_status'] == 'CONTINUUM':
                assert r['kind'] == 'CONTINUUM_ALIAS' and r['differences_K'] is None and list(map(F, r['gap_K'])) == [0, 0]
                times = [p['Cc'] / p['k'] for p in ps]
                assert all(p['Cm'] / p['g'] == t for p, t in zip(ps, times)) and len(set(times)) == 1
                assert len({p['Cs'] for p in ps}) == len({p['Cc'] + p['Cm'] for p in ps}) == 1
            else:
                assert frame['parent_inverse_status'] == 'TWO_CANDIDATES' and len(ps) == 2 and r['kind'] == 'FINITE_PAIR'
                assert len(r['differences_K']) == 5
                first = scalar_trajectory(ps[0], h0, h1, tau, rise)
                second = scalar_trajectory(ps[1], h0, h1, tau, rise)
                trajectories += 2
                absolute = []
                for a, b, enclosure in zip(first, second, r['differences_K'], strict=True):
                    lo, hi = map(F, enclosure)
                    assert lo <= hi and hi - lo <= F(1, 10**12)
                    expected = decimal(heat / h0) * (a - b)
                    assert decimal(lo) <= expected <= decimal(hi), (n, expected, lo, hi)
                    absolute.append([F(0) if lo <= 0 <= hi else min(abs(lo), abs(hi)), max(abs(lo), abs(hi))])
                    checked += 1
                gap = [max(a[0] for a in absolute), max(a[1] for a in absolute)]
                assert list(map(F, r['gap_K'])) == gap
            assert r['noise'] == check_noise(r['gap_K'], inp['absolute_readout_error_K'])
    counts = {'source_cases': 576, 'parent_slots': 2304, 'ramp_slots': 6912,
              'slot_kinds': dict(Counter(r['kind'] for r in s['rows'])), 'noise_views': 27648,
              'noise_statuses': dict(Counter(v for r in s['rows'] for v in r['noise'])), 'numerical_trajectories': trajectories,
              'stored_sample_differences': checked, 'exact_generator_energy_identities': trajectories * 16 * 5}
    assert s['counts'] == counts
    assert s['source_binding_sha256'] == records.sha(records.HERE / 'source-binding.json')
    assert s['parent_study_sha256'] == records.sha(records.PARENT / 'results/study.json') and s['parent_audit_sha256'] == records.sha(records.PARENT / 'results/audit.json')
    assert set(s) == {'version', 'status', 'freeze_sha256', 'source_binding_sha256', 'parent_study_sha256', 'parent_audit_sha256',
                      'counts', 'rows', 'new_measurements', 'physical_parameters_identified', 'physical_noise_or_actuator_bandwidth_identified',
                      'physical_validation', 'native_model_changed_or_admitted', 'full_electrothermal_motion_equivalence', 'parent_arbitrary_cooling_alias_proof_reused', 'operating_authority'}
    return {'version': records.VERSION, 'status': 'PASS', 'freeze_sha256': pin, 'study_sha256': records.sha(records.HERE / 'results/study.json'),
            'counts': counts, 'separate_scalar_trajectories': trajectories, 'sample_difference_enclosures_checked': checked,
            'new_primary_state_numeric_or_study_imported': False, 'shared_written_network_and_Taylor_recurrence': True,
            'analytic_continuum_proof_reused_and_invariants_rechecked': True, 'formal_proof_assistant': False, 'physical_validation': False}


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('mode', choices=['capture', 'replay'])
    p.add_argument('--freeze-sha256', required=True)
    p.add_argument('--study-sha256', required=True)
    p.add_argument('--audit-sha256')
    args = p.parse_args()
    assert records.sha(records.HERE / 'results/study.json') == args.study_sha256
    obj = verify(records.load(records.HERE / 'results/study.json'), args.freeze_sha256)
    path = records.HERE / 'results/audit.json'
    if args.mode == 'capture':
        records.write(path, obj)
    elif records.sha(path) != args.audit_sha256 or path.read_bytes() != records.encoded(obj):
        raise ValueError('exact audit replay')
    print({'status': 'PASS', 'mode': args.mode, 'sha256': records.sha(path), 'counts': obj['counts']})
