"""Check continuation fits by enumerating the convex objective's exact knots."""

from collections import defaultdict
from fractions import Fraction as Q
from math import ceil, floor

from run_prefix_error import encode, need


def same(a, b, message):
    need(encode(a) == encode(b), message)


def minimum(points, cap, radius, amp):
    knots = {Q(0), cap}
    for last, slope, measured in points:
        if slope != 0:
            crossing = (measured - last) / slope
            if 0 < crossing < cap:
                knots.add(crossing)
    return min((sum(abs(last + k * s - y) for last, s, y in points) + len(points) * radius * (1 + amp * k), k)
               for k in knots)[1]


def check_scores(samples, study, scale, threshold, times):
    expected = {}
    for group, arms in samples.items():
        for arm, radii in arms.items():
            for radius, variants in radii.items():
                for label, per_time in variants.items():
                    metrics = []
                    for j, t in enumerate(times):
                        loss = [max(y - lo, hi - y) for lo, hi, y in per_time[j]]
                        divisor = len(loss) * scale
                        lower = Q(sum(floor(e * scale) for e in loss), divisor)
                        upper = Q(sum(ceil(e * scale) for e in loss), divisor)
                        metrics.append({"time_s": t, "worst_mean_absolute_error_K_bounds": [lower, upper],
                                        "worst_maximum_absolute_error_K": max(loss),
                                        "possible_underprediction_count": sum(y - lo > threshold for lo, _, y in per_time[j])})
                    expected.setdefault(group, {}).setdefault(arm, {}).setdefault(radius, {})[label] = metrics
    same(study["summary"], expected, "all independently aggregated condition and horizon score cells")
    return sum(len(metrics) for arms in expected.values() for radii in arms.values()
               for variants in radii.values() for metrics in variants.values())


def audit(plan, parent, grid, forecast, transfer, prefix, saved, marker):
    need(all(saved[k] == v for k, v in marker.items()), "same frozen outcome and method labels")
    issue = transfer["issue_times_s"]
    times = transfer["target_times_s"]
    need(issue == [0, 30, 60, 90] and times == saved["times_s"] == prefix["times_s"], "unchanged clocks")
    need(grid["rows"].keys() == saved["rows"].keys() == prefix["rows"].keys() == forecast["rows"].keys(),
         "all target cells represented")
    data = {n: [Q(v) for v in r["grid_surface_C"]] for n, r in grid["rows"].items()}
    classes = defaultdict(list)
    ids = {n: r["identity"] for n, r in grid["rows"].items()}
    slope = {}
    centered = [Q(t) - Q(sum(issue), len(issue)) for t in issue]
    square = sum(t*t for t in centered)
    ols_coefficients = [30 * t / square for t in centered]
    slope_bases = {"last_two": [Q(0), Q(0), -Q(1), Q(1)], "four_read_ols": ols_coefficients}
    same(plan["temperature_slope_bases"], slope_bases, "four-reading OLS coefficients independently derived")
    for name, temperatures in data.items():
        model, _, temp, rate = ids[name]
        classes[model, temp, rate].append(name)
        slope[name] = {"last_two": temperatures[3] - temperatures[2],
                       "four_read_ols": 30 * sum(t * y for t, y in zip(centered, temperatures[:4], strict=True)) / square}
        same(temperatures[:4], forecast["rows"][name]["issue_surface_C"], "same issue readings")
        same(temperatures[4:], prefix["rows"][name]["observed_C"], "same evaluation readings")
    need(len(classes) == 18 and all(len(peers) == 6 for peers in classes.values()), "full measured specimen design")
    variants = ["persistence"]
    variants.extend(k + "/" + f for k in slope_bases for f in ("full", *("fit_" + d for d in plan["training_radii_K"])))
    samples = {}
    fits = row_cases = 0
    for name, row in saved["rows"].items():
        model, cell, temp, rate = ids[name]
        same(row["identity"], ids[name], "original specimen identity")
        same(row["observed_C"], data[name][4:], "original scored values")
        need(set(row["arms"]) == set(parent["arms"]), "both donor regimes")
        groups = ["all", f"{model}/{temp}C/{rate}C_rate"]
        for arm, card in row["arms"].items():
            if arm == "matched":
                pool = classes[model, temp, rate]
            else:
                need(arm == "other_conditions_mean", "registered other-condition arm")
                pool = [p for (m, t, r), peers in classes.items() if m == model and (t, r) != (temp, rate) for p in peers]
            expected_donors = sorted(p for p in pool if ids[p][1] != cell)
            same(card["donors"], expected_donors, "held-out cell excluded across all conditions")
            need(set(card["variants"]) == set(variants), "every registered continuation arm")
            for j, t in enumerate(times):
                cap = Q(t - issue[-1], 30)
                y = data[name][4 + j]
                bounds = {}
                for label, rec in card["variants"].items():
                    if label == "persistence":
                        factor, coefficients = Q(0), [Q(0)] * 4
                    else:
                        basis, training = label.split("/", 1)
                        coefficients = slope_bases[basis]
                        if training == "full":
                            factor = cap
                        else:
                            penalty_amp = sum(map(abs, coefficients))
                            pairs = [(data[p][3], slope[p][basis], data[p][4+j]) for p in expected_donors]
                            factor = minimum(pairs, cap, Q(training.removeprefix("fit_")), penalty_amp)
                            fits += 1
                    weights = [factor * v for v in coefficients]
                    weights[-1] += 1
                    gain = sum(map(abs, weights))
                    center = sum(a * b for a, b in zip(weights, data[name][:4], strict=True))
                    need(sum(weights) == 1 and Q(rec["factors"][j]) == factor, "exact smallest minimizing slope coefficient")
                    need(Q(rec["nominal_C"][j]) == center and Q(rec["issue_gain"][j]) == gain,
                         "exact affine temperature and independent-noise operator norm")
                    bounds[label] = center, gain
                    row_cases += 1
                for rad in plan["stress_radii_K"]:
                    radius = Q(rad)
                    endpoints = {label: (p - radius * gain, p + radius * gain) for label, (p, gain) in bounds.items()}
                    for label in plan["preserved_modal_forecasts"]:
                        endpoints[label] = tuple(map(Q, prefix["rows"][name]["arms"][arm][rad][label][j]))
                    for group in groups:
                        groups_for_radius = samples.setdefault(group, {}).setdefault(arm, {}).setdefault(rad, {})
                        for label, (lo, hi) in endpoints.items():
                            groups_for_radius.setdefault(label, defaultdict(list))[j].append((lo, hi, y))
    cells = check_scores(samples, saved, plan["published_mean_resolution_units_per_K"],
                         Q(parent["underprediction_threshold_K"]), times)
    return {"status": "PASS", "traces_checked": len(data), "held_out_donor_sets_checked": len(data) * len(parent["arms"]),
            "convex_fit_minima_checked": fits, "causal_affine_forecasts_checked": row_cases,
            "grouped_score_cells_checked": cells}
