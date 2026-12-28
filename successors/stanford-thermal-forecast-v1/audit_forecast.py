"""Audit prefix fits, donor-only selection and late forecasts in power coordinates."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
import json

from run_forecast import encode, need, summarize


def elimination(matrix, readings=None):
    """Reduce a square matrix, returning its determinant or its solved RHS."""
    data = [list(row) + ([] if readings is None else [readings[i]]) for i, row in enumerate(matrix)]
    determinant = Q(1)
    for i, row in enumerate(data):
        pivot = row[i]
        need(pivot != 0, "full-rank passive basis")
        determinant *= pivot
        data[i] = [value/pivot for value in row]
        for j in range(len(data)):
            if j != i:
                ratio = data[j][i]
                data[j] = [a-ratio*b for a, b in zip(data[j], data[i], strict=True)]
    return determinant if readings is None else [row[-1] for row in data]


def design(rates, n):
    rows = [tuple([Q(1)]+[Q(j) if x == 1 else x**j for x in rates]) for j in range(n)]
    rank = len(rates)+1
    supports = []
    for ids in combinations(range(4), rank+1):
        vectors = [rows[j] for j in ids]
        weights = [(-1)**i*elimination(vectors[:i]+vectors[i+1:]) for i in range(len(ids))]
        supports.append((ids, weights, sum(map(abs, weights))))
    return rows, supports


def predict(model, signal):
    basis, supports = model
    scores = [sum(signal[j]*w for j, w in zip(ids, weights, strict=True)) for ids, weights, _ in supports]
    best = max(range(len(scores)), key=lambda a: abs(scores[a])/supports[a][2])
    ids, weights, norm = supports[best]
    correction = scores[best]/norm
    basis_rows = [basis[j] for j in ids[:-1]]
    targets = [signal[j]-correction*(1 if w > 0 else -1) for j, w in zip(ids[:-1], weights[:-1], strict=True)]
    fit = elimination(basis_rows, targets)
    values = [sum(w*a for w, a in zip(row, fit, strict=True)) for row in basis]
    need(max(abs(s-p) for s, p in zip(signal[:4], values[:4], strict=True)) == abs(correction),
         "independent early error attained")
    return values[4:], abs(correction)


def select(donors, errors):
    return min((sum(values), j) for j, values in enumerate(zip(*(errors[k] for k in donors), strict=True)))


def verify_group(saved, grids, candidates, identities, counters):
    predictions = {}
    errors = {}
    for mode, options in candidates.items():
        predictions[mode] = {n: [predict(model, trace) for _, model in options] for n, trace in grids.items()}
        errors[mode] = {n: [sum(abs(v-y) for v, y in zip(point, grids[n][4:], strict=True)) for point, _ in records]
                        for n, records in predictions[mode].items()}
        counters["independent_candidate_forecasts"] += len(options)*len(grids)
    for name, grid in grids.items():
        row = saved[name]
        donors = sorted(k for k in grids if identities[k][1] != identities[name][1])
        need(sorted(row["donors"]) == donors and len(donors) == 5 and name not in donors,
             "whole target cell withheld from candidate selection")
        need(list(map(Q, row["issue_surface_C"])) == grid[:4] and list(map(Q, row["observed_target_C"])) == grid[4:],
             "immutable early and late readings")
        modified = [*grid[:4], *(y+100 for y in grid[4:])]
        for label, options in candidates.items():
            score, index = select(donors, errors[label])
            rates, model = options[index]
            forecast, loss = predictions[label][name][index]
            output = row["forecasts"][label]
            need(tuple(map(Q, output["retentions"])) == rates and Q(output["donor_mae_K"]) == score/25
                 and list(map(Q, output["predicted_C"])) == forecast and Q(output["prefix_error_K"]) == loss,
                 "independent donor optimum and held-out tail")
            changed_errors = dict(errors[label])
            changed_errors[name] = [sum(abs(v-y) for v, y in zip(point, modified[4:], strict=True))
                                    for point, _ in predictions[label][name]]
            need(changed_errors[name][index] != errors[label][name][index]
                 and select(donors, changed_errors) == (score, index)
                 and predict(model, modified) == (forecast, loss), "changed target tail leaves fit and choice identical")
            counters["held_out_tail_controls"] += 1
        linear, error = predictions["one_mode"][name][-1]
        need(list(map(Q, row["forecasts"]["linear"]["predicted_C"])) == linear
             and Q(row["forecasts"]["linear"]["prefix_error_K"]) == error
             and list(map(Q, row["forecasts"]["persistence"]["predicted_C"])) == [grid[3]]*5,
             "same information comparators")
        counters["held_out_forecasts"] += 1


def audit(plan, earlier, upstream, saved, marker):
    need(all(saved[k] == v for k, v in marker.items()) and saved["issue_times_s"] == plan["issue_times_s"]
         and saved["target_times_s"] == plan["target_times_s"] and saved["rows"].keys() == upstream["rows"].keys(),
         "complete sealed forecast roster")
    n = len(earlier["times_s"])
    grid = tuple(map(Q, earlier["retention_grid"]))
    candidates = {"one_mode": [((x,), design((x,), n)) for x in (*grid, Q(1))],
                  "two_modes": [(rates, design(rates, n)) for rates in combinations(grid, 2)]}
    need({k:len(v) for k,v in candidates.items()} == saved["candidate_counts"], "same full candidate grid")
    groups, identities = defaultdict(dict), {}
    for name, row in upstream["rows"].items():
        model, cell, temp, rate = identities[name] = row["identity"]
        record = saved["rows"][name]
        need(record["identity"] == row["identity"] and row["status"] == "bounded" and len(row["grid_surface_C"]) == n
             and record["one_state_incompatible"] == (Q(row["minimum_error_K"][0]) > Q(1, 4)), "same frozen trace labels")
        groups[model, temp, rate][name] = list(map(Q, row["grid_surface_C"]))
    counts = Counter()
    for observations in groups.values():
        verify_group(saved["rows"], observations, candidates, identities, counts)
    need(len(groups) == 18 and counts["held_out_forecasts"] == 108
         and saved["summary"] == json.loads(encode(summarize(plan, saved["rows"]))), "all scores and causal roles")
    return {"status": "PASS", "counts": dict(counts)}
