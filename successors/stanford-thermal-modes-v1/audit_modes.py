"""Verify modal fits using exponent coordinates and independent divided differences."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import lcm

from run_modes import need, summarize


def square_minor(x, y, indices):
    a, b, c = indices
    return x[a]*y[b] + x[b]*y[c] + x[c]*y[a] - y[a]*x[b] - y[b]*x[c] - y[c]*x[a]


def check_grid(row, readings, grid, quadruples):
    pairs = list(combinations(grid, 2))
    pair = tuple(map(Q, row["pair_retention"]))
    need(pair in pairs, "attaining pair lies in the registered grid")
    required = Q(row["minimum_grid_error_K"])
    refs = row["lower_certificate_indices"]
    need(len(refs) == len(pairs) and all(0 <= j < len(quadruples) for j in refs), "complete finite-grid proof")
    for (x, y), pos in zip(pairs, refs, strict=True):
        x_values = [x**j for j in range(len(readings))]
        y_values = [y**j for j in range(len(readings))]
        indices = quadruples[pos]
        weights = [(-1)**i*square_minor(x_values, y_values, indices[:i]+indices[i+1:]) for i in range(4)]
        need(all(weights), "independent full-rank exponential basis")
        # An admissible perturbation must remove this exact violation.
        score = abs(sum(w*readings[idx] for w, idx in zip(weights, indices, strict=True)))/sum(map(abs, weights))
        need(score >= required, "one lower bound per registered pair")
        if (x, y) == pair:
            need(score == required, "direct equality for the winning pair")
    a, b, c = map(Q, row["fit"])
    x, y = pair
    fit = [a + b*(1-x**j)/(1-x) + c*(1-y**j)/(1-y) for j in range(len(readings))]
    need(max(abs(actual-model) for actual, model in zip(readings, fit, strict=True)) == required,
         "independent finite-grid upper witness")
    return len(pairs)


def coefficients(ids):
    """Construct the divided-difference linear form by a Newton triangle."""
    degree = len(ids)-1
    diagonal = [tuple(Q(j == i) for j in range(len(ids))) for i in range(len(ids))]
    for width in range(1, len(ids)):
        diagonal = [tuple((right-left)/(ids[i+width]-ids[i]) for left, right in zip(a, b, strict=True))
                    for i, (a, b) in enumerate(zip(diagonal, diagonal[1:]))]
    weights = diagonal[0]
    scale = lcm(*(w.denominator for w in weights)) * (-1)**degree
    integer = tuple(int(w*scale) for w in weights)
    return integer, sum(map(abs, integer))


def check_shape(row, readings, differences):
    scale = lcm(*(y.denominator for y in readings))
    values = [int(y*scale) for y in readings]
    # The maxima may be negative if all inequalities are strictly satisfied.
    margins = []
    for ids, (weights, norm) in differences:
        margins.append((Q(sum(values[i]*coefficient for i, coefficient in zip(ids, weights, strict=True)),
                          norm*scale), ids))
    warm = max(margins)
    cool = max((-margin, ids) for margin, ids in margins)
    for label, (value, ids) in (("warming", warm), ("cooling", cool)):
        observed = row["same_sign_shape"][label]
        need(Q(observed["necessary_error_K"]) == max(0, value) and observed["witness_indices"] == list(ids),
             "independently reconstructed shape bound")


def audit(plan, archived, saved, marker):
    need(all(saved[k] == v for k, v in marker.items()) and saved["times_s"] == plan["times_s"]
         and saved["rows"].keys() == archived["rows"].keys(), "complete paired result")
    n = len(plan["times_s"])
    grid = tuple(map(Q, plan["retention_grid"]))
    quadruples = tuple(combinations(range(n), 4))
    differences = [(ids, coefficients(ids)) for d in range(2, n+1) for ids in combinations(range(n), d)]
    counts = Counter()
    for name, row in saved["rows"].items():
        upstream = archived["rows"][name]
        need(row["identity"] == upstream["identity"] and row["one_state_error_K"] == upstream["minimum_error_K"],
             "same registered cell, chamber and rate")
        values = list(map(Q, upstream["grid_surface_C"]))
        need(len(values) == n, "same observed grid")
        checks = check_grid(row, values, grid, quadruples)
        need(checks == saved["retention_pairs"] and len(differences) == saved["shape_constraints"],
             "every candidate and shape constraint covered")
        check_shape(row, values, differences)
        counts["pair_lower_certificates"] += checks
        counts["shape_per_orientation"] += len(differences)
        counts["fit_trajectories"] += 1
        counts["sample_predictions"] += n
    need(counts["fit_trajectories"] == 108 and summarize(plan, saved["rows"]) == saved["summary"],
         "all summarized outcomes reproduced")
    return {"status": "PASS", "counts": dict(counts)}
