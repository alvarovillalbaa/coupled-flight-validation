"""Audit each common schedule through full signed histories and rank the subsets."""

from fractions import Fraction as Q
from itertools import combinations

from audit_poly import (check_long_horizon, chronological_contrast, gap, overlaps,
                        signed_observations, weights_for)
from run_common import AMBIGUOUS, FINITE, record


def audit_schedules(plan, degree, schedules):
    expected = []
    signs = (1, -1, 1, -1, 1)[:degree+2]
    for block in plan["block_durations_s"]:
        for wait in (block * m for m in plan["wait_in_block_lengths"]):
            clocks = [block + j*(block+wait) for j in range(len(signs))]
            if clocks[-1] > plan["per_run_deadline_s"]:
                continue
            weights = weights_for(clocks)
            record.need(sum(abs(w) for w in weights) == 2 and
                        all(sum(w*t**k for w,t in zip(weights, clocks, strict=True)) == 0
                            for k in range(degree+1)), "exact moment cancellation")
            expected.append({"block_s": block, "wait_s": wait, "end_s": clocks[-1]})
    record.need(schedules == expected, "complete registered common schedule catalogue")
    return signs


def score_table(rows, schedules, eps, budgets):
    count = len(schedules)
    widest = max(budgets)
    selections = [p for n in range(1, widest+1) for p in combinations(range(count), n)]
    selections.append(tuple(range(count)))
    scores = {}
    for indices in selections:
        lower, upper = zip(*((max(row[j][0] for j in indices), max(row[j][1] for j in indices))
                             for row in rows), strict=True)
        scores[indices] = {"schedule_indices": list(indices), "run_time_s": sum(schedules[j]["end_s"] for j in indices),
                           "coverage": [sum(x > eps for x in lower), sum(x > eps for x in upper)],
                           "critical_halfwidth_K": [min(lower), min(upper)]}
    return scores


def audit_scores(recorded, direct, schedules, eps, budgets, summary):
    exact = score_table(recorded, schedules, eps, budgets)
    independent = score_table(direct, schedules, eps, budgets)
    for key, score in exact.items():
        comparison = independent[key]
        record.need(score["coverage"] == comparison["coverage"]
                    and overlaps(score["critical_halfwidth_K"], comparison["critical_halfwidth_K"]),
                    "independent coverage and radius for every subset")
    full = tuple(range(len(schedules)))
    record.need(record.encoded(summary["full_catalogue"]) == record.encoded(exact[full])
                and record.encoded(summary["single_schedule_scores"]) ==
                record.encoded([exact[(j,)] for j in full]), "same recorded catalogue scores")
    certified = {}
    for budget in budgets:
        eligible = [k for k in exact if len(k) <= budget]
        entry = certified[str(budget)] = {}
        for objective in ("coverage", "critical_halfwidth_K"):
            ranked = sorted(eligible, key=lambda k: (-exact[k][objective][0], exact[k]["run_time_s"], k))
            chosen = exact[ranked[0]]
            interval = [chosen[objective][0], max(exact[k][objective][1] for k in eligible)]
            reference = [max(independent[k][objective][side] for k in eligible) for side in range(2)]
            record.need(overlaps(interval, reference) and
                        record.encoded(summary["by_schedule_budget"][str(budget)][objective]) ==
                        record.encoded(chosen | {"optimal_interval": interval}), "same bounded catalogue optimum")
            entry[objective] = reference
    return {"subsets_verified": len(exact), "independent_optimum_intervals": certified}


def audit(plan, context, previous, study, marker):
    _, thermal, inherited, cards, _ = context
    scale, power, eps, high = map(Q, (thermal["scale"], plan["reference_peak_W"],
                                     plan["epsilon_K"], plan["high_error_control_K"]))
    record.need(all(study[k] == v for k,v in marker.items())
                and study["high_error_obstructions"] == len(cards) == plan["source_cards"],
                "same frozen study and high-error inventory")
    groups = study["degrees"]
    record.need(set(groups) == set(map(str, plan["polynomial_degrees"])), "same drift degrees")
    signs = {d: audit_schedules(plan, int(d), group["schedules"]) for d, group in groups.items()}
    records = {d: iter(g["rows"]) for d,g in groups.items()}
    recorded, direct = ({d: [] for d in groups} for _ in range(2))
    checker = check_long_horizon.independent()
    excluded = []
    count = 0
    for (card, identity), peak, old in zip(cards, inherited["rows"], previous["rows"], strict=True):
        i, pin = card["parameter_index"], identity["source_parameters_sha256"]
        record.need(all(r["parameter_index"] == i and r["source_parameters_sha256"] == pin for r in (old,peak)),
                    "same audited pair identity")
        lo, hi = map(Q, peak["peak_step_gap_K_per_W"])
        record.need(power*hi <= high and old["high_error_class"] == AMBIGUOUS, "same high-error obstruction")
        if power*hi <= eps:
            record.need(old["low_error_class"] == AMBIGUOUS, "same nominal all-duration obstruction")
            excluded.append([i, pin])
            continue
        record.need(power*lo > eps and old["low_error_class"] == FINITE, "same candidate set")
        model = tuple(Q(card["parameters"][k]) for k in record.NAMES)
        at = signed_observations(thermal, model, (scale*model[0], *model[1:]), checker)
        for degree, group in groups.items():
            pair, row = next(records[degree])
            record.need(pair == [i,pin], "complete canonical pair order")
            primary = []
            independent = []
            for entry, enclosure in zip(group["schedules"], row, strict=True):
                block, wait = entry["block_s"], entry["wait_s"]
                wave = ((block//2, 1), (block//2, -1))
                clocks, delta = chronological_contrast(at, wave, signs[degree], wait, power)
                bounds = tuple(x/4 for x in gap(delta))
                a,b = map(Q, enclosure)
                record.need(clocks[-1] == entry["end_s"] and 0 <= a <= b and overlaps(bounds, (a,b))
                            and (a > eps, b > eps) == tuple(x > eps for x in bounds),
                            "independent full-history radius and nominal classification")
                primary.append((a,b))
                independent.append(bounds)
                count += 1
            recorded[degree].append(primary)
            direct[degree].append(independent)
        at.cache_clear()
    record.need(excluded == study["excluded_at_nominal_error"] and all(next(r, None) is None for r in records.values()),
                "complete admitted and excluded records")
    return {"status": "PASS", "pairs_classified": len(cards), "chronological_histories_verified": count,
            "by_degree": {d: audit_scores(recorded[d], direct[d], group["schedules"], eps,
                                         plan["maximum_selected_schedules"], group["summary"])
                          for d,group in groups.items()}}
