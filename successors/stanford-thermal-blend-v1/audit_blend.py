"""Verify nested selection and weights in power and breakpoint coordinates."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
import json

from audit_forecast import design, predict
from run_blend import MODES, encode, need, summarize, weight


def exact_minimum(points):
    a = [Q(0), Q(1)]
    for left, right, y in points:
        if right != left:
            w = (y-left)/(right-left)
            if 0 < w < 1:
                a.append(w)
    return min((sum(abs((1-w)*left+w*right-y) for left, right, y in points), w) for w in a)[1]


def select(candidates, totals, fit_names):
    return min(candidates, key=lambda rates: (sum(totals[n][rates] for n in fit_names), rates))


def weights_from_inner(inner, observations):
    positions = []
    for i in range(5):
        examples = [(v[0][i], v[1][i], observations[n][4+i]) for n, v in inner.items()]
        positions.append(exact_minimum(examples))
    return positions


def audit_group(samples, candidates, outer_rows, results, counts):
    predictions, losses = {}, {}
    for label, cards in candidates.items():
        predictions[label] = {n: {r: predict(m, s)[0] for r, m in cards.items()} for n, s in samples.items()}
        losses[label] = {n: {r: sum(abs(x-y) for x, y in zip(p, samples[n][4:], strict=True))
                             for r, p in forecasts.items()} for n, forecasts in predictions[label].items()}
        counts["independent_candidate_forecasts"] += len(cards)*len(samples)
    for target, trace in samples.items():
        row = outer_rows[target]
        found = results[target]
        donors = row["donors"]
        need(set(donors) == set(samples) - {target} and len(donors) == 5 and set(found["inner"]) == set(donors),
             "exact whole specimen exclusion")
        need(list(map(Q, row["observed_target_C"])) == trace[4:] and list(map(Q, row["issue_surface_C"])) == trace[:4],
             "same prefix and held-out verification readings")
        published = {}
        changed_signal = trace[:4] + [y+100 for y in trace[4:]]
        changed = samples | {target: changed_signal}
        changed_losses = {}
        for label, cards in candidates.items():
            saved = row["forecasts"][label]
            rates = select(cards, losses[label], donors)
            reference = predictions[label][target][rates]
            need(tuple(map(Q, saved["retentions"])) == rates and list(map(Q, saved["predicted_C"])) == reference,
                 "outer base rates and forecast independently reproduced")
            published[label] = reference
            variant = {r: sum(abs(x-y) for x, y in zip(p, changed_signal[4:], strict=True))
                       for r, p in predictions[label][target].items()}
            changed_losses[label] = losses[label] | {target: variant}
            need(variant[rates] != losses[label][target][rates] and select(cards, changed_losses[label], donors) == rates
                 and predict(cards[rates], changed_signal)[0] == reference, "target tail change cannot affect outer forecast")
        inner = {}
        for donor in donors:
            report = found["inner"][donor]
            names = report["fit_cells"]
            need(set(names) == set(donors) - {donor} and len(names) == 4, "nested fold excludes target and validation donor")
            forecasts = []
            for label, cards in candidates.items():
                output = report["forecasts"][label]
                rates = select(cards, losses[label], names)
                expected = predictions[label][donor][rates]
                need(rates == select(cards, changed_losses[label], names) and tuple(map(Q, output["retentions"])) == rates
                     and list(map(Q, output["predicted_C"])) == expected, "literal four-donor selection and validation forecast")
                forecasts.append(expected)
                counts["nested_modal_forecasts"] += 1
            inner[donor] = forecasts
        optimum = weights_from_inner(inner, samples)
        need(list(map(Q, found["two_mode_weights"])) == optimum == weights_from_inner(inner, changed),
             "exact smallest loss minimizer unaffected by target future")
        a, b = [published[k] for k in MODES]
        actual = list(map(Q, found["fitted_blend_predicted_C"]))
        half = list(map(Q, found["half_weight_predicted_C"]))
        need(actual == [(1-w)*x+w*y for x, y, w in zip(a, b, optimum, strict=True)] and
             half == [(x+y)/2 for x, y in zip(a, b, strict=True)], "same withheld blend and fixed average")
        counts["target_tail_controls"] += 1
        counts["held_out_forecasts"] += 1
        counts["weight_optima"] += len(optimum)


def audit(earlier, grid, outer, saved, marker):
    need(all(saved[k] == v for k, v in marker.items()) and saved["issue_times_s"] == outer["issue_times_s"]
         and saved["target_times_s"] == outer["target_times_s"]
         and saved["rows"].keys() == outer["rows"].keys() == grid["rows"].keys(), "complete sealed nesting roster")
    rates = tuple(map(Q, earlier["retention_grid"]))
    families = {"one_mode": [(r,) for r in (*rates, Q(1))], "two_modes": list(combinations(rates, 2))}
    candidates = {label: {r: design(r, len(earlier["times_s"])) for r in options}
                  for label, options in families.items()}
    need({k:len(v) for k,v in candidates.items()} == outer["candidate_counts"], "same candidate grids")
    groups = defaultdict(dict)
    for name, row in grid["rows"].items():
        m, cell, t, r = row["identity"]
        need(row["identity"] == outer["rows"][name]["identity"] and row["status"] == "bounded", "preserved measured identity")
        groups[m, t, r][name] = list(map(Q, row["grid_surface_C"]))
    counts = Counter()
    for names in groups.values():
        need(len({grid["rows"][n]["identity"][1] for n in names}) == len(names) == 6, "six different cells in each group")
        audit_group(names, candidates, outer["rows"], saved["rows"], counts)
    fixtures = [
        ([(Q(0), Q(1), Q(1,4)), (Q(0), Q(1), Q(3,4))], Q(1,4)),
        ([(Q(2), Q(2), Q(1))], Q(0)),
        ([(Q(3), Q(1), Q(0))], Q(1)),
        ([(Q(1), Q(3), Q(0))], Q(0)),
    ]
    for points, expected in fixtures:
        need(weight(points) == exact_minimum(points) == expected, "exact tie and endpoint controls")
    need(len(groups) == 18 and counts == Counter(independent_candidate_forecasts=29916, held_out_forecasts=108,
                nested_modal_forecasts=1080, target_tail_controls=108, weight_optima=540)
         and saved["summary"] == json.loads(encode(summarize(saved["rows"], outer))), "all independently verified outcomes")
    return {"status": "PASS", "counts": dict(counts), "weight_edge_controls": len(fixtures)}
