"""Blind interval inverse with preconditioning and root-family enclosures."""
from fractions import Fraction as Q
import record

I, box, det, poly, evaluate = record.IV.I, record.IV.box, record.IV.det, record.IV.poly, record.IV.evaluate


def solve_exact(a, b):
    n = len(b)
    matrix = [[Q(v) for v in row]+[Q(rhs)] for row, rhs in zip(a, b, strict=True)]
    for j in range(n):
        pivot = next((i for i in range(j, n) if matrix[i][j]), None)
        if pivot is None:
            raise ArithmeticError('SINGULAR_MIDPOINT_SYSTEM')
        matrix[j], matrix[pivot] = matrix[pivot], matrix[j]
        scale = matrix[j][j]
        matrix[j] = [v/scale for v in matrix[j]]
        for i in range(n):
            if i != j:
                factor = matrix[i][j]
                matrix[i] = [a-factor*b for a, b in zip(matrix[i], matrix[j], strict=True)]
    return [row[-1] for row in matrix]


def verified_solve(a, b):
    middle = [[v.mid() for v in row] for row in a]
    columns = [solve_exact(middle, [Q(i == j) for i in range(3)]) for j in range(3)]
    R = [[columns[j][i] for j in range(3)] for i in range(3)]
    center = [record.IV.down(v) for v in solve_exact(middle, [v.mid() for v in b])]
    E = [[I(int(i == j))-sum((I(R[i][k])*a[k][j] for k in range(3)), I(0)) for j in range(3)] for i in range(3)]
    A = [[max(abs(v.lo), abs(v.hi)) for v in row] for row in E]
    rho = max(map(sum, A))
    if rho >= 1:
        raise ArithmeticError('PRECONDITIONER_CONTRACTION_UNRESOLVED')
    residual = [b[i]-sum((a[i][j]*center[j] for j in range(3)), I(0)) for i in range(3)]
    z = [sum((I(R[i][j])*residual[j] for j in range(3)), I(0)) for i in range(3)]
    Z = [max(abs(v.lo), abs(v.hi)) for v in z]
    radius = solve_exact([[Q(i == j)-A[i][j] for j in range(3)] for i in range(3)], Z)
    padding = Q(1, 2**300)/(1-rho)
    radius = [record.IV.up(v+padding) for v in radius]
    if min(radius) < 0 or any(radius[i] < Z[i]+sum(A[i][j]*radius[j] for j in range(3)) for i in range(3)):
        raise ArithmeticError('LINEAR_SUPERSOLUTION_UNRESOLVED')
    certificate = {'center': center, 'radii': radius, 'contraction_upper': rho}
    return [I(v-r, v+r) for v, r in zip(center, radius, strict=True)], certificate


def roots(coefficients, protocol):
    a, b = coefficients[2].mid(), coefficients[1].mid()
    lo, hi = record.IV.sqrt_bounds(a*a-3*b)
    d = (lo+hi)/2
    points = [Q(0), (-a-d)/3, (-a+d)/3, Q(1)]
    if not all(points[i] < points[i+1] for i in range(3)):
        raise ArithmeticError('ROOT_TEST_POINTS_OUTSIDE_UNIT_INTERVAL')
    signs = [-1, 1, -1, 1]

    def sign(at):
        value = evaluate(coefficients+[I(1)], at)
        return 1 if value.lo > 0 else -1 if value.hi < 0 else 0

    if [sign(at) for at in points] != signs:
        raise ArithmeticError('ROOT_SIGNS_UNRESOLVED')
    result, stops = [], []
    for j in range(3):
        left, right = points[j:j+2]
        stop = 'ITERATION_BUDGET'
        for _ in range(protocol['root_max_iterations']):
            if right-left <= Q(1, 2**protocol['root_target_bits']):
                stop = 'TARGET_WIDTH'
                break
            midpoint = (left+right)/2
            direction = sign(midpoint)
            if direction == signs[j]:
                left = midpoint
            elif direction == -signs[j]:
                right = midpoint
            else:
                l, r = (left+midpoint)/2, (midpoint+right)/2
                first, last = sign(l), sign(r)
                if first == signs[j]:
                    left = l
                if last == -signs[j]:
                    right = r
                if first != signs[j] and last != -signs[j]:
                    stop = 'SIGN_STAGNATION'
                    break
        if not 0 < left < right < 1:
            raise ArithmeticError('ROOT_FAMILY_NOT_STRICTLY_INTERIOR')
        result.append(I(left, right))
        stops.append(stop)
    if not result[0].hi < result[1].lo or not result[1].hi < result[2].lo:
        raise ArithmeticError('ROOT_FAMILIES_NOT_DISJOINT')
    return result, stops


def cauer(B, D):
    b0, b1, b2 = B
    d0, d1, d2, d3 = D
    Cm = d3/b2
    g = (d2-Cm*b1)/b2
    R0, R1 = d0-g*b0, d1-Cm*b0-g*b1
    Cs = -g*g*b2/R1
    L = (-g*g*b1-Cs*R0)/R1
    R2 = -g*g*b0-L*R0
    k = -R2/R0
    return (k*R1/R0, Cs, Cm, k, g, L-g-k)


def finite(observations, q, spacing, budget, protocol):
    if len(observations) != 7 or q <= 0 or spacing <= 0 or budget < 0:
        raise ValueError('seven readings,known positive heat/time,nonnegative error')
    yy = [I(a-budget, b+budget) for a, b in observations]
    moments = [yy[j+1]-yy[j] for j in range(6)]
    H = [[moments[i+j] for j in range(3)] for i in range(3)]
    diagnostic = {'naive_hankel_determinant': det(H).pair()}
    try:
        M = [[v.mid() for v in row] for row in H]
        if not M[0][0] > 0 or not M[0][0]*M[1][1]-M[0][1]*M[1][0] > 0 or not det(M) > 0:
            raise ArithmeticError('MIDPOINT_HANKEL_NOT_POSITIVE_DEFINITE')
        coefficients, linear = verified_solve(H, [-v for v in moments[3:]])
        atoms, stops = roots(coefficients, protocol)
        weights, weight_linear = verified_solve([[z**j for z in atoms] for j in range(3)], moments[:3])
        if any(v.lo <= 0 for v in weights):
            raise ArithmeticError('WEIGHT_POSITIVITY_UNRESOLVED')
        rates = [I(-record.IV.logarithm(v.hi).hi/spacing, -record.IV.logarithm(v.lo).lo/spacing) for v in atoms]
        residues = [w*l/(q*(1-z)) for w, l, z in zip(weights, rates, atoms, strict=True)]
        D = [I(1)]
        for rate in rates:
            D = poly(D, [rate, I(1)])
        B = [I(0) for _ in range(3)]
        for i, residue in enumerate(residues):
            term = [I(1)]
            for j, rate in enumerate(rates):
                if i != j:
                    term = poly(term, [rate, I(1)])
            B = [a+residue*b for a, b in zip(B, term, strict=True)]
        parameters = cauer(B, D)
        if any(v.lo <= 0 for v in parameters):
            raise ArithmeticError('PARAMETER_POSITIVITY_UNRESOLVED')
        return dict(diagnostic, status='CERTIFIED_CONDITIONAL_ENCLOSURE', linear=linear, weight_linear=weight_linear,
                    coefficients=[v.pair() for v in coefficients], roots=[v.pair() for v in atoms], root_stops=stops,
                    weights=[v.pair() for v in weights], rates=[v.pair() for v in rates], residues=[v.pair() for v in residues],
                    B=[v.pair() for v in B], D=[v.pair() for v in D],
                    parameters={name: v.pair() for name, v in zip(record.NAMES, parameters, strict=True)})
    except ArithmeticError as exc:
        return dict(diagnostic, status='NUMERICALLY_UNRESOLVED', reason=str(exc))


def trial(observations, q, spacing, epsilon, protocol):
    result = finite(observations, q, spacing, 2*epsilon, protocol)
    if result['status'] != 'CERTIFIED_CONDITIONAL_ENCLOSURE':
        return False, result, None
    width = max((Q(b)-Q(a))/Q(a) for a, b in result['parameters'].values())
    return width <= Q(protocol['relative_diameter']), result, width
