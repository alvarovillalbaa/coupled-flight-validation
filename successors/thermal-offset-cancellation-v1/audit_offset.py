"""Verify two-read contrasts with the independent signed thermal solver."""

from collections import Counter
from fractions import Fraction as Q

from audit_timing import check_endpoint, check_long_horizon, integrate_holds, signed_observations
from run_offset import AMBIGUOUS, FINITE, OPEN, record


def overlaps(first, second):
    a, b = map(Q, first)
    c, d = map(Q, second)
    return max(a, c) <= min(b, d)


def chronological(time, cut, sign):
    half = Q(time, 2)
    s = Q(cut)
    record.need(sign in (-1, 1) and 0 <= s <= half, "in-range signed balanced window")
    wave = [(half-s, -sign), (half, sign), (s, -sign)]
    record.need(sum(x for x, _ in wave) == time and sum(x*y for x, y in wave) == 0, "exact heat ledger at a read")
    return wave


def audit_initial(card, robust, prior, at, model, target, peak, plan, counts):
    time = card["first_time_s"]
    if time is None:
        record.need(card["registered_upper_search_exhausted"], "registered horizon search remains open")
        counts["finite_initial_without_bracket"] += 1
        return
    a, b = time
    limit = card["upper_search_time_s"]
    record.need(prior["first_time_s"][0] <= a < b <= limit <= 1 << plan["maximum_initial_reference_horizon_power_of_two"]
                and limit > 0 and limit & (limit - 1) == 0, "valid bracket within the registered horizon roster")
    unknown = card["unresolved_test_s"]
    record.need(unknown == sorted(set(unknown)) and all(prior["first_time_s"][0] <= t <= limit for t in unknown),
                "preserve all recorded indeterminate probes")
    low, high = card["lower_certificate"], card["upper_certificate"]
    if low is None:
        record.need(a == prior["first_time_s"][0], "known calibrated failure still fails at the larger threshold")
    else:
        check_endpoint(at, low, a, target, False, model[2], model[4], peak)
    if high[0] == "feasible_only":
        gained = integrate_holds(chronological(b, high[4], high[1]), at)
        record.need(b == limit and min(gained[0], Q(high[-2])) > target and overlaps(gained, high[-2:]),
                    "attained fallback by signed propagation")
    else:
        check_endpoint(at, high, b, target, True, model[2], model[4], peak)
    counts["initial_brackets_verified"] += 1
    robust.append((a, b))


def audit_opposite(card, times, prior, at, target, waits, counts):
    first = prior["first_time_s"][1]
    certificate = prior["upper_certificate"]
    wave = chronological(first, certificate[4], certificate[1])
    reversal = [(length, -sign) for length, sign in wave]
    first_gain = integrate_holds(wave, at)
    record.need(first_gain[0] > target/2 and card["first_read_s"] == first,
                "same independently verified first terminal read")
    probes = card["wait_probes"]
    record.need(0 < len(probes) <= len(waits) and waits[:len(probes)] == [x[0] for x in probes], "registered wait roster prefix")
    result = card["second_read_s"]
    for i, (wait, low, high) in enumerate(probes):
        wave2 = [*wave, (wait, 0), *reversal]
        read2 = 2 * first + wait
        record.need(sum(d for d, _ in wave2) == read2 and sum(d*s for d, s in wave2) == 0, "both blocks retain state and exact net heat")
        second = integrate_holds(wave2, at)
        delta = first_gain[0] - second[1], first_gain[1] - second[0]
        proposed = Q(low), Q(high)
        record.need(overlaps(delta, proposed), "independent full-history contrast interval")
        if i == len(probes) - 1 and result is not None:
            record.need(result == read2 and (min(delta[0], proposed[0]) > target or max(delta[1], proposed[1]) < -target),
                        "strict discrimination under a constant offset")
            counts["opposite_witnesses_verified"] += 1
            counts["opposite_without_wait"] += wait == 0
            times.append(result)
        else:
            record.need(max(proposed[0], -proposed[1]) <= target, "retained earlier probe lacks a published strict certificate")
        counts["wait_probes_verified"] += 1
    if result is None:
        record.need(len(probes) == len(waits), "registered wait search exhausted while theorem proves a finite design")


def audit(plan, context, saved, marker):
    _, parent, inherited, cards, calibrated = context
    checker = check_long_horizon.independent()
    power = Q(plan["reference_peak_W"])
    target = 4 * Q(plan["epsilon_K"]) / power
    scale = Q(parent["scale"])
    waits = [0, *(2**i for i in range(plan["maximum_wait_power_of_two"] + 1))]
    horizon = {"initial_reference": Counter(), "opposite_blocks": Counter()}
    brackets, seconds = [], []
    counts = Counter()
    record.need(all(saved[k] == v for k, v in marker.items()), "same fixed experiment")
    for (card, identity), old, baseline, row in zip(cards, inherited["rows"], calibrated["rows"], saved["rows"], strict=True):
        record.need(row["parameter_index"] == card["parameter_index"] == old["parameter_index"] == baseline["parameter_index"]
                    and row["source_parameters_sha256"] == identity["source_parameters_sha256"]
                    == old["source_parameters_sha256"] == baseline["source_parameters_sha256"], "same authored pair")
        lo, hi = map(Q, old["peak_step_gap_K_per_W"])
        bounds = {"initial_reference": target, "opposite_blocks": target/2}
        for key, threshold in bounds.items():
            case = row[key]
            state = case["status"]
            horizon[key][state] += 1
            if 2*power*hi <= power*threshold:
                record.need(case == {"status": AMBIGUOUS}, "global bounded impulse excludes this read contrast")
            elif 2*power*lo > power*threshold:
                record.need(state == FINITE, "strict global finite theorem applies")
            else:
                record.need(case == {"status": OPEN}, "retained unresolved all-horizon class")
        record.need(2*power*hi <= 2*Q(plan["high_error_control_K"]), "high-error global spread obstruction")
        counts["high_error_models_checked"] += 1
        prior = baseline["budgets"][0]
        record.need(row["opposite_blocks"]["status"] == prior["all_horizon_status"], "same all-horizon finite set")
        if prior["all_horizon_status"] == FINITE:
            model = tuple(Q(card["parameters"][k]) for k in record.NAMES)
            at = signed_observations(parent, model, (scale * model[0], *model[1:]), checker)
            if row["initial_reference"]["status"] == FINITE:
                audit_initial(row["initial_reference"], brackets, prior, at, model, target, hi, plan, counts)
            audit_opposite(row["opposite_blocks"], seconds, prior, at, target, waits, counts)

    record.need(counts["high_error_models_checked"] == plan["source_cards"] and brackets and seconds, "complete audited experiment")
    a, b = zip(*brackets, strict=True)
    expected = {"all_horizon_counts": horizon, "high_error_all_horizon_ambiguous": plan["source_cards"],
                "initial_reference_certified_brackets": counts["initial_brackets_verified"],
                "initial_reference_one_second_brackets": sum(y == x + 1 for x, y in brackets),
                "initial_reference_earliest_s": [min(a), min(b)], "initial_reference_latest_s": [max(a), max(b)],
                "opposite_blocks_witnesses": counts["opposite_witnesses_verified"],
                "opposite_blocks_without_wait": counts["opposite_without_wait"],
                "opposite_blocks_latest_witness_s": max(seconds),
                "certified_by_deadline_s": {str(t): {"initial_reference": len([k for k in b if k <= t]),
                                                    "opposite_blocks": len([k for k in seconds if k <= t])}
                                            for t in plan["report_deadlines_s"]}}
    record.need(saved["summary"] == expected, "independent audited timing and deadline summary")
    return {"status": "PASS", **counts}
