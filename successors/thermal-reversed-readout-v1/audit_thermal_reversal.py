"""Verify complete drift contrast catalogues and chronological heat histories."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import ceil, floor, gcd, lcm

from run_thermal_reversal import joined_bank, record, scores
from audit_poly import (check_long_horizon, contrast, gap, integrate_holds,
                        overlaps, signed_observations, weights_for)


def null_vector(design, indices):
    a = [[Q(design[i][j]) for i in indices] for j in range(len(design[0]))]
    pivots = []
    for column in range(len(indices)):
        r = len(pivots)
        pivot = next((p for p in range(r, len(a)) if a[p][column]), None)
        if pivot is None:
            continue
        a[r], a[pivot] = a[pivot], a[r]
        a[r] = [v/a[r][column] for v in a[r]]
        for i, row in enumerate(a):
            if i != r and row[column]:
                a[i] = [x-row[column]*y for x, y in zip(row, a[r], strict=True)]
        pivots.append(column)
    if len(pivots) != len(indices)-1:
        return None
    free, = set(range(len(indices)))-set(pivots)
    vector = [Q(1)]*len(indices)
    for r, k in enumerate(pivots):
        vector[k] = -a[r][free]
    if any(w == 0 for w in vector):
        return None
    scale = lcm(*(w.denominator for w in vector))
    values = [int(w*scale) for w in vector]
    primitive = gcd(*values)*(1 if values[0] > 0 else -1)
    return tuple((i, w//primitive) for i, w in zip(indices, values, strict=True))


@cache
def enumerate_supports(clock, n, degree, mode):
    design = tuple(tuple(t**k for k in range(degree+1)) + ((int(i >= n),) if mode == "common_clock_with_step" else ())
                   for i, t in enumerate(clock))
    bank = set()
    for size in range(2, len(design[0])+2):
        for indices in combinations(range(len(clock)), size):
            candidate = null_vector(design, indices)
            if candidate is not None:
                record.need(all(sum(w*design[i][j] for i, w in candidate) == 0 for j in range(len(design[0]))),
                            "literal zero bias moments")
                bank.add(candidate)
    return tuple(sorted(bank))


def audit_designs(schedules, degree, plan):
    generated = joined_bank(schedules, degree, plan)
    independent = {}
    for i, entry in enumerate(schedules):
        block, wait, end = entry["block_s"], entry["wait_s"], entry["end_s"]
        time = tuple(range(block, end+1, block+wait))
        record.need(len(time) == degree+2 and time[-1] == end, "same absolute read clocks")
        for pause in plan["reset_gaps_in_run_lengths"]:
            clock = time + tuple(t+(1+pause)*end for t in time)
            for mode in plan["bias_models"]:
                bank = enumerate_supports(tuple(t//block for t in clock), len(time), degree, mode)
                record.need(bank == generated[i, pause, mode], "every minimal circuit recovered by independent elimination")
                independent[i, pause, mode] = bank
    return independent


def reference_history(at, block, wait, count, power):
    by_sign = []
    clocks = []
    for s in (1, -1):
        segments = []
        readings = []
        for i in range(count):
            if segments:
                segments.append((wait, 0))
            effective = s*(-1)**i
            segments.extend(((block//2, effective), (block//2, -effective)))
            record.need(sum(dt*u for dt, u in segments) == 0, "net heat zero at every read")
            bounds = integrate_holds(segments, at)
            readings.append(tuple(v*power for v in bounds))
            if s > 0:
                clocks.append(sum(dt for dt, _ in segments))
        by_sign.append(readings)
    for (a, b), (c, d) in zip(*by_sign, strict=True):
        record.need((a, b) == (-d, -c), "full histories verify opposite response after reset")
    return clocks, by_sign[0]+by_sign[1]


def independent_radius(values, bank):
    low, high = 0, 0
    for row in bank:
        center = spread = norm = 0
        for i, w in row:
            a, b = values[i]
            center += w*(a+b)
            spread += abs(w)*(b-a)
            norm += abs(w)
        low = max(low, (abs(center)-spread)//(4*norm))
        high = max(high, -(-(abs(center)+spread)//(4*norm)))
    return low, high


def small_control():
    modes = ("common_clock", "common_clock_with_step")
    clocks = (1, 2, 4, 5)
    vectors = ((0, 0, 0, 0), (1, 2, 4, 5), (1, 2, 7, 8), (1, 0, -1, 0))
    expected = (((0, 0), (0, 0), (250, 250), (312, 313)),
                ((0, 0), (0, 0), (0, 0), (250, 250)))
    # A two-parameter polynomial and a free step over two equally spaced trials.
    for mode, targets in zip(modes, expected, strict=True):
        bank = enumerate_supports(clocks, 2, 1, mode)
        seen = tuple(independent_radius([(1000*v, 1000*v) for v in values], bank) for values in vectors)
        record.need(seen == targets, "exact constant, drift, offset jump and non-polynomial controls")
    return 8


def audit(plan, prior, context, old, saved, marker):
    record.need(all(saved[k] == v for k, v in marker.items()), "original reversed readout capture")
    _, thermal, inherited, cards, _ = context
    scale, power, eps, high = map(Q, (thermal["scale"], prior["reference_peak_W"],
                                     prior["epsilon_K"], prior["high_error_control_K"]))
    units = plan["ticks_per_K"]
    groups = saved["degrees"]
    banks = {d: audit_designs(group["schedules"], int(d), plan) for d, group in groups.items()}
    counts = Counter()
    checker = check_long_horizon.independent()
    verified = {d: {mode: [] for mode in plan["bias_models"]} for d in groups}
    pairs, omitted = [], []
    record.need(groups.keys() == old["degrees"].keys() and saved["high_error_obstructions"] == len(cards), "complete thermal catalogue")
    for (card, identity), peak in zip(cards, inherited["rows"], strict=True):
        pair = [card["parameter_index"], identity["source_parameters_sha256"]]
        record.need(pair == [peak["parameter_index"], peak["source_parameters_sha256"]], "same source pair identity")
        lo, hi = map(Q, peak["peak_step_gap_K_per_W"])
        record.need(power*hi <= high, "same high-error exclusion at every duration")
        if power*hi <= eps:
            omitted.append(pair)
            continue
        record.need(power*lo > eps, "same finite candidate cohort")
        i = len(pairs)
        pairs.append(pair)
        model = tuple(Q(card["parameters"][k]) for k in record.NAMES)
        at = signed_observations(thermal, model, (scale*model[0], *model[1:]), checker)
        for d, group in groups.items():
            earlier = old["degrees"][d]
            old_identity, old_bounds = earlier["rows"][i]
            record.need(old_identity == pair and group["schedules"] == earlier["schedules"], "same fixed schedule identities")
            row = {mode: {str(pause): [] for pause in plan["reset_gaps_in_run_lengths"]} for mode in plan["bias_models"]}
            for j, entry in enumerate(group["schedules"]):
                n = int(d)+2
                clocks, responses = reference_history(at, entry["block_s"], entry["wait_s"], n, power)
                base = tuple(x/4 for x in gap(contrast(responses[:n], weights_for(clocks), Q(1))))
                a, b = map(Q, old_bounds[j])
                record.need(overlaps((a, b), base) and (a > eps, b > eps) == tuple(x > eps for x in base),
                            "literal history reproduces independent drift control")
                values = [(floor(a*units), ceil(b*units)) for a, b in responses]
                for pause in plan["reset_gaps_in_run_lengths"]:
                    for mode in plan["bias_models"]:
                        independent = independent_radius(values, banks[d][j, pause, mode])
                        primary = group["pair_radii_ticks"][mode][i][str(pause)][j]
                        record.need(overlaps(independent, primary)
                                    and tuple(x > eps*units for x in independent) == tuple(x > eps*units for x in primary),
                                    "literal joined history supports exact threshold classification")
                        row[mode][str(pause)].append(independent)
                        counts["paired_schedule_radii_checked"] += 1
                counts["full_histories_checked"] += 2
            for mode, data in row.items():
                verified[d][mode].append(data)
        at.cache_clear()
    record.need(omitted == saved["excluded_at_nominal_error"] == old["excluded_at_nominal_error"]
                and pairs == saved["pair_ids"] and len(pairs) == plan["expected_nominal_pairs"], "complete finite and excluded cohort")
    for d, group in groups.items():
        expected = scores(plan, group["schedules"], group["pair_radii_ticks"], eps*units)
        literal = scores(plan, group["schedules"], verified[d], eps*units)
        record.need(expected == group["summary"], "recorded score arithmetic")
        for pause, modes in literal.items():
            for mode, card in modes.items():
                reported = expected[pause][mode]
                for a, b in zip(reported["all_schedules"], card["all_schedules"], strict=True):
                    record.need(a["coverage"] == b["coverage"] and overlaps(a["critical_halfwidth_ticks"], b["critical_halfwidth_ticks"]),
                                "same empirical roster and uniform radius for each schedule")
                    counts["schedule_scores_checked"] += 1
                for metric, best in card["best"].items():
                    record.need(overlaps(best["optimal_interval"], reported["best"][metric]["optimal_interval"]),
                                "same best catalogue score")
    counts["small_contrast_controls"] = small_control()
    counts["designs_checked"] = sum(len(bank) for bank in banks.values())
    return {"status": "PASS", **counts}
