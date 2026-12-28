"""Independent certificate reader; no new inverse or search imports."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import json
import sys
import record

I = record.IV.I
LEGACY = record.legacy_auditor()


def exact_inverse(a):
    determinant = (a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])
                   -a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])
                   +a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]))
    if determinant == 0:
        raise ValueError('singular midpoint')
    cofactors = []
    for i in range(3):
        row = []
        for j in range(3):
            sub = [[a[r][c] for c in range(3) if c != j] for r in range(3) if r != i]
            row.append((-1)**(i+j)*(sub[0][0]*sub[1][1]-sub[0][1]*sub[1][0]))
        cofactors.append(row)
    return [[cofactors[j][i]/determinant for j in range(3)] for i in range(3)]


def add(a, b):
    return [a[0]+b[0], a[1]+b[1]]


def multiply(a, b):
    corners = [x*y for x in a for y in b]
    return [min(corners), max(corners)]


def linear(a, b, certificate, proposed):
    """Exact rational interval sums, not the primary Gaussian solve/rounding path."""
    assert set(certificate) == {'center', 'radii', 'contraction_upper'}
    mid = [[v.mid() for v in row] for row in a]
    R = exact_inverse(mid)
    center, radius = [list(map(Q, certificate[k])) for k in ['center', 'radii']]
    assert len(center) == len(radius) == len(proposed) == 3 and min(radius) >= 0
    A = []
    for i in range(3):
        row = []
        for j in range(3):
            value = [Q(i == j), Q(i == j)]
            for k in range(3):
                term = multiply([-R[i][k], -R[i][k]], [a[k][j].lo, a[k][j].hi])
                value = add(value, term)
            row.append(max(map(abs, value)))
        A.append(row)
    rho = Q(certificate['contraction_upper'])
    assert 0 <= max(map(sum, A)) <= rho < 1
    residual = []
    for i in range(3):
        value = [b[i].lo, b[i].hi]
        for j in range(3):
            value = add(value, multiply([-center[j], -center[j]], [a[i][j].lo, a[i][j].hi]))
        residual.append(value)
    Z = []
    for i in range(3):
        value = [Q(0), Q(0)]
        for j in range(3):
            value = add(value, multiply([R[i][j], R[i][j]], residual[j]))
        Z.append(max(map(abs, value)))
    assert all(radius[i] >= Z[i]+sum(A[i][j]*radius[j] for j in range(3)) for i in range(3))
    for i, values in enumerate(proposed):
        lo, hi = map(Q, values)
        assert lo <= center[i]-radius[i] <= center[i]+radius[i] <= hi
    return [record.IV.read(v) for v in proposed]


REFUSALS = {'SINGULAR_MIDPOINT_SYSTEM', 'PRECONDITIONER_CONTRACTION_UNRESOLVED', 'LINEAR_SUPERSOLUTION_UNRESOLVED',
            'MIDPOINT_HANKEL_NOT_POSITIVE_DEFINITE', 'NEGATIVE_DISCRIMINANT', 'ROOT_TEST_POINTS_OUTSIDE_UNIT_INTERVAL',
            'ROOT_SIGNS_UNRESOLVED', 'ROOT_FAMILY_NOT_STRICTLY_INTERIOR', 'ROOT_FAMILIES_NOT_DISJOINT',
            'WEIGHT_POSITIVITY_UNRESOLVED', 'DIVISOR_CONTAINS_ZERO', 'PARAMETER_POSITIVITY_UNRESOLVED',
            'NONPOSITIVE_LOG'}


def certificate(y, q, spacing, budget, result):
    yy = [I(a-budget, b+budget) for a, b in y]
    moments = [yy[j+1]-yy[j] for j in range(6)]
    H = [[moments[i+j] for j in range(3)] for i in range(3)]
    assert result['naive_hankel_determinant'] == record.IV.det(H).pair()
    if result['status'] == 'NUMERICALLY_UNRESOLVED':
        assert set(result) == {'status', 'reason', 'naive_hankel_determinant'} and result['reason'] in REFUSALS
        return False
    assert result['status'] == 'CERTIFIED_CONDITIONAL_ENCLOSURE'
    assert set(result) == {'status', 'naive_hankel_determinant', 'linear', 'weight_linear', 'coefficients', 'roots',
                           'root_stops', 'weights', 'rates', 'residues', 'B', 'D', 'parameters'}
    M = [[v.mid() for v in row] for row in H]
    assert M[0][0] > 0 and M[0][0]*M[1][1]-M[0][1]*M[1][0] > 0 and record.IV.det(M) > 0
    c = linear(H, [-v for v in moments[3:]], result['linear'], result['coefficients'])
    z = [record.IV.read(v) for v in result['roots']]
    assert len(z) == 3 and all(0 < v.lo < v.hi < 1 for v in z) and z[0].hi < z[1].lo and z[1].hi < z[2].lo
    assert len(result['root_stops']) == 3 and all(v in ['TARGET_WIDTH', 'SIGN_STAGNATION', 'ITERATION_BUDGET'] for v in result['root_stops'])
    for j, root in enumerate(z):
        left, right = [record.IV.evaluate(c+[I(1)], v) for v in [root.lo, root.hi]]
        assert (left.hi < 0 and right.lo > 0) if j % 2 == 0 else (left.lo > 0 and right.hi < 0)
    w = linear([[v**j for v in z] for j in range(3)], moments[:3], result['weight_linear'], result['weights'])
    assert all(v.lo > 0 for v in w)
    rates = [record.IV.read(v) for v in result['rates']]
    assert len(rates) == 3
    for root, rate in zip(z, rates, strict=True):
        assert rate.lo > 0 and LEGACY.exp_negative(rate.lo*spacing)[0] >= root.hi and LEGACY.exp_negative(rate.hi*spacing)[1] <= root.lo
    residues = [v*l/(q*(1-atom)) for v, l, atom in zip(w, rates, z, strict=True)]
    assert result['residues'] == [v.pair() for v in residues]
    D = [I(1)]
    for rate in rates:
        D = record.IV.poly(D, [rate, I(1)])
    B = [I(0), I(0), I(0)]
    for i, residue in enumerate(residues):
        term = [I(1)]
        for j, rate in enumerate(rates):
            if i != j:
                term = record.IV.poly(term, [rate, I(1)])
        B = [x+residue*y for x, y in zip(B, term, strict=True)]
    assert result['B'] == [v.pair() for v in B] and result['D'] == [v.pair() for v in D]
    parameters = LEGACY.exact_extract(B, D)
    assert min(v.lo for v in parameters) > 0
    assert result['parameters'] == {name: v.pair() for name, v in zip(record.NAMES, parameters, strict=True)}
    return True


def trace_shape(radius, protocol):
    trials = radius['trials']
    assert 1 <= len(trials) <= protocol['maximum_radius_trials_per_card']
    assert len({v['halving_exponent'] for v in trials}) == len(trials)
    for trial in trials:
        assert set(trial) == {'halving_exponent', 'accepted', 'status', 'reason', 'relative_diameter', 'full_result_sha256'}
        assert type(trial['halving_exponent']) is int and 0 <= trial['halving_exponent'] <= protocol['maximum_halving_exponent']
        assert len(trial['full_result_sha256']) == 64 and set(trial['full_result_sha256']) <= set('0123456789abcdef')
        if trial['status'] == 'NUMERICALLY_UNRESOLVED':
            assert not trial['accepted'] and trial['reason'] in REFUSALS and trial['relative_diameter'] is None
        else:
            assert trial['status'] == 'CERTIFIED_CONDITIONAL_ENCLOSURE' and trial['reason'] is None
            assert trial['accepted'] == (Q(trial['relative_diameter']) <= Q(protocol['relative_diameter']))
    at = 0

    def next_value(exponent):
        nonlocal at
        assert at < len(trials) and trials[at]['halving_exponent'] == exponent
        value = trials[at]
        at += 1
        return value['accepted']

    exponent, bad, good = 0, None, None
    while exponent <= protocol['maximum_halving_exponent']:
        if next_value(exponent):
            good = exponent
            break
        bad = exponent
        exponent = 1 if exponent == 0 else exponent*2
    if good is None:
        assert at == len(trials) and radius['status'] == 'UNRESOLVED_RADIUS_CAP'
        assert set(radius) == {'status', 'trials', 'accepted', 'adjacent_larger'}
        assert radius['accepted'] is None and radius['adjacent_larger'] is None
        return None
    if bad is not None:
        while good-bad > 1:
            middle = (good+bad)//2
            if next_value(middle):
                good = middle
            else:
                bad = middle
    assert at == len(trials)
    assert set(radius) == {'status', 'trials', 'halving_exponent', 'epsilon_K', 'data_box_halfwidth_K',
                           'accepted', 'relative_diameter', 'adjacent_larger'}
    assert radius['status'] == 'CERTIFIED_POSITIVE_UNIFORM_RADIUS' and radius['halving_exponent'] == good
    epsilon = Q(protocol['radius_ceiling_K'])/2**good
    assert epsilon > 0 and Q(radius['epsilon_K']) == epsilon and Q(radius['data_box_halfwidth_K']) == 2*epsilon
    accepted = next(v for v in trials if v['halving_exponent'] == good)
    assert accepted['full_result_sha256'] == record.digest(radius['accepted']) and accepted['relative_diameter'] == radius['relative_diameter']
    assert radius['adjacent_larger'] == (None if good == 0 else next(v for v in trials if v['halving_exponent'] == good-1))
    return epsilon


def verify(report, protocol, pin):
    assert 'inverse' not in sys.modules and 'study' not in sys.modules
    assert report['status'] == 'PASS' and report['version'] == record.VERSION and report['freeze_sha256'] == pin
    assert report['source_study_sha256'] == record.sha(record.PARENT/'results/study.json')
    assert report['relative_diameter_target'] == protocol['relative_diameter'] and report['limits'] == protocol['limits']
    assert report['uniform_doubled_error_box'] is True
    assert all(report[k] is False for k in ['maximal_noise_tolerance_claimed', 'statistical_coverage_claimed',
                                           'noisy_point_uniqueness_claimed', 'physical_validation', 'native_admission'])
    assert report['new_measurements'] == 0 and report['operating_authority'] == 'none'
    assert set(report) == {'status', 'version', 'freeze_sha256', 'source_study_sha256', 'counts', 'fixed_summary',
                           'tape', 'relative_diameter_target', 'uniform_doubled_error_box', 'maximal_noise_tolerance_claimed',
                           'statistical_coverage_claimed', 'noisy_point_uniqueness_claimed', 'new_measurements',
                           'physical_validation', 'native_admission', 'operating_authority', 'limits'}
    tape = record.read_tape(report['tape'])
    assert set(tape) == {'rows'} and len(tape['rows']) == 1328
    old = record.source()
    fixed_counts, radii = Counter(), Counter()
    certificates = root_families = determinant_zero = trial_count = 0
    epsilons = []
    for index, (row, source) in enumerate(zip(tape['rows'], old, strict=True)):
        assert set(row) == {'parameter_index', 'source_observations_sha256', 'fixed', 'radius'}
        assert row['parameter_index'] == index and row['source_observations_sha256'] == record.digest(source['observations_K'])
        y = [tuple(map(Q, pair)) for pair in source['observations_K']]
        assert len(row['fixed']) == 2
        for error, result in zip(map(Q, protocol['fixed_comparison_budgets_K']), row['fixed'], strict=True):
            valid = certificate(y, Q(protocol['step_W']), Q(protocol['spacing_s']), error, result)
            certificates += valid
            fixed_counts[str(error), result['status'], result.get('reason', '')] += 1
            if valid:
                assert all(Q(a) <= Q(source['parameters'][name]) <= Q(b) for name, (a, b) in result['parameters'].items())
        radius = row['radius']
        epsilon = trace_shape(radius, protocol)
        radii[radius['status']] += 1
        trial_count += len(radius['trials'])
        if epsilon is not None:
            result = radius['accepted']
            assert certificate(y, Q(protocol['step_W']), Q(protocol['spacing_s']), 2*epsilon, result)
            certificates += 1
            width = max((Q(b)-Q(a))/Q(a) for a, b in result['parameters'].values())
            assert width == Q(radius['relative_diameter']) <= Q(protocol['relative_diameter'])
            assert all(Q(a) <= Q(source['parameters'][name]) <= Q(b) for name, (a, b) in result['parameters'].items())
            root_families += sum(Q(b)-Q(a) > Q(1, 2**protocol['root_target_bits']) for a, b in result['roots'])
            determinant_zero += Q(result['naive_hankel_determinant'][0]) <= 0
            epsilons.append(epsilon)
        if (index+1) % 100 == 0:
            print(json.dumps({'independently_checked_noise_cards': index+1}), flush=True)
    counts = {'source_cards': 1328, 'fixed_positive_error_roles': 2656, 'radius_roles': 1328,
              'radius_status_counts': dict(radii), 'radius_trials': trial_count}
    fixed = [{'error_halfwidth_K': error, 'status': status, 'reason': reason, 'count': count}
             for (error, status, reason), count in sorted(fixed_counts.items())]
    assert report['counts'] == counts and report['fixed_summary'] == fixed
    return {'status': 'PASS', 'version': record.VERSION, 'freeze_sha256': pin, 'counts': counts,
            'certified_inverse_boxes_checked': certificates, 'preconditioned_linear_supersolutions_checked': 2*certificates,
            'positive_uniform_radii_checked': len(epsilons), 'epsilon_range_K': None if not epsilons else [str(min(epsilons)), str(max(epsilons))],
            'accepted_root_families_wider_than_point_target': root_families,
            'accepted_naive_determinant_boxes_crossing_zero': determinant_zero,
            'source_forward_readings_reused_in_place': 9296, 'source_forward_synthesis_reexecuted': False,
            'primary_inverse_or_search_imported': False, 'shared_interval_primitives_algebra_and_source_boxes': True,
            'refusal_hashes_are_primary_replay_evidence_not_nonexistence_proofs': True,
            'maximal_noise_tolerance_claimed': False, 'physical_validation': False}


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('mode', choices=['capture', 'replay'])
    cli.add_argument('--freeze-sha256', required=True)
    cli.add_argument('--study-sha256', required=True)
    cli.add_argument('--audit-sha256')
    args = cli.parse_args()
    p = record.checked(args.freeze_sha256)
    path = record.HERE/'results/study.json'
    assert record.sha(path) == args.study_sha256
    result = verify(record.load(path), p, args.freeze_sha256)
    result['study_sha256'] = args.study_sha256
    target = record.HERE/'results/audit.json'
    if args.mode == 'capture':
        record.write(target, result)
    else:
        assert record.sha(target) == args.audit_sha256 and target.read_bytes() == record.encoded(result)
    print(json.dumps({'status': 'PASS', 'counts': result['counts'], 'audit_sha256': record.sha(target)}))
