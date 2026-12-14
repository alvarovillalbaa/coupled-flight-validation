"""Verify the drift contrasts from independently propagated full histories."""

from collections import Counter
from fractions import Fraction as Q

from audit_offset import chronological, overlaps
from audit_timing import check_long_horizon, integrate_holds, signed_observations
from run_offset import AMBIGUOUS, FINITE, OPEN, record


def audit_triplet(saved, at, wave, duration, waits, power, threshold):
    probes, reported = saved["wait_probes"], saved["read_times_s"]
    record.need(0 < len(probes) <= len(waits) and waits[:len(probes)] == [p[0] for p in probes],
                "complete registered wait prefix")
    reverse = [(length, -sign) for length, sign in wave]
    weights = (Q(1, 2), -1, Q(1, 2))
    for i, (wait, low, high) in enumerate(probes):
        gap = [(Q(wait), 0)]
        histories = (wave, [*wave, *gap, *reverse], [*wave, *gap, *reverse, *gap, *wave])
        clocks = [sum(d for d, _ in h) for h in histories]
        record.need(clocks[0] == duration and clocks[0] < clocks[1] < clocks[2]
                    and sum(weights) == sum(w*t for w, t in zip(weights, clocks, strict=True)) == 0
                    and sum(map(abs, weights)) == 2, "affine-free reading weights on exact clocks")
        record.need(all(sum(d*s for d, s in h) == 0 and all(d >= 0 and abs(s) <= 1 for d, s in h)
                        for h in histories), "zero net energy and bounded power through every read")
        response = [integrate_holds(h, at) for h in histories]
        contributions = [sorted((w*a, w*b)) for w, (a, b) in zip(weights, response, strict=True)]
        direct = tuple(power*sum(side) for side in zip(*contributions, strict=True))
        claimed = Q(low), Q(high)
        record.need(overlaps(direct, claimed), "independent full-history drift contrast agrees")
        if reported is not None and i == len(probes)-1:
            record.need(reported == clocks and (min(direct[0], claimed[0]) > threshold
                                                or max(direct[1], claimed[1]) < -threshold),
                        "independent strict three-read discrimination")
        else:
            record.need(max(claimed[0], -claimed[1]) <= threshold, "earlier registered probe kept without strict proof")
    record.need(reported is not None or len(probes) == len(waits), "no omitted registered wait")
    return len(probes)


def audit_control(saved, prior, at, wave, power, eps):
    t1, t2 = saved["read_times_s"]
    wait, lo, hi = prior["wait_probes"][-1]
    record.need((t1, t2) == (prior["first_read_s"], prior["second_read_s"])
                and t1 == sum(d for d, _ in wave) and t2 == 2*t1+wait,
                "same frozen two-read timing")
    first = integrate_holds(wave, at)
    second = integrate_holds([*wave, (wait, 0), *((d, -s) for d, s in wave)], at)
    direct = power*(first[0]-second[1]), power*(first[1]-second[0])
    archived = power*Q(lo), power*Q(hi)
    record.need(overlaps(direct, archived), "independent two-block control contrast agrees")
    gap = max(archived[0], -archived[1]), max(-archived[0], archived[1])
    bounds = [(g-4*eps)/(2*(t2-t1)) for g in gap]
    record.need(max(direct[0], -direct[1]) > 4*eps and 0 < bounds[0] <= bounds[1]
                and list(map(Q, saved["critical_rate_K_per_s"])) == bounds,
                "critical drift interval from independently checked two-read witness")
    return bounds


def audit(plan, offset_plan, context, previous, saved, marker):
    _, parent, inherited, cards, calibrated = context
    checker = check_long_horizon.independent()
    power, eps, high = map(Q, (parent["reference_peak_W"], offset_plan["epsilon_K"], offset_plan["high_error_control_K"]))
    scale = Q(parent["scale"])
    waits = [0, *(2**i for i in range(plan["maximum_wait_power_of_two"]+1))]
    counts, low_classes, high_classes = Counter(), Counter(), Counter()
    control = {rate: Counter() for rate in plan["two_read_drift_rate_K_per_s"]}
    times, original_times = [], []
    record.need(all(saved[k] == v for k, v in marker.items()), "same frozen drift experiment")
    for (card, ident), peak, terminal, old, row in zip(cards, inherited["rows"], calibrated["rows"], previous["rows"],
                                                      saved["rows"], strict=True):
        index, pin = card["parameter_index"], ident["source_parameters_sha256"]
        record.need(all(p["parameter_index"] == index and p["source_parameters_sha256"] == pin
                        for p in (peak, terminal, old, row)), "same independently audited thermal pair")
        lo, hi = map(Q, peak["peak_step_gap_K_per_W"])
        low_state = AMBIGUOUS if power*hi <= eps else FINITE if power*lo > eps else OPEN
        record.need(row["low_error_class"] == low_state and power*hi <= high and row["high_error_class"] == AMBIGUOUS,
                    "same all-duration response classifications")
        low_classes[low_state] += 1
        high_classes[AMBIGUOUS] += 1
        if low_state != FINITE:
            record.need("three_reads" not in row and "two_read_control" not in row, "no invented witness outside finite set")
            continue
        model = tuple(Q(card["parameters"][k]) for k in record.NAMES)
        at = signed_observations(parent, model, (scale*model[0], *model[1:]), checker)
        prior = terminal["budgets"][0]
        duration, cert = prior["first_time_s"][1], prior["upper_certificate"]
        wave = chronological(duration, cert[4], cert[1])
        record.need(power*integrate_holds(wave, at)[0] > 2*eps, "independent strictly separating tail-free limit")
        three = row["three_reads"]
        counts["wait_probes_verified"] += audit_triplet(three, at, wave, duration, waits, power, 4*eps)
        if three["read_times_s"]:
            times.append(three["read_times_s"][-1])
            counts["three_read_witnesses_verified"] += 1
            counts["three_read_without_wait"] += three["wait_probes"][-1][0] == 0
        pair = row["two_read_control"]
        a, b = audit_control(pair, old["opposite_blocks"], at, wave, power, eps)
        for rate in control:
            d = Q(rate)
            control[rate]["separated" if d < a else "overlap" if d >= b else "unresolved"] += 1
        original_times.append(pair["read_times_s"][-1])
        counts["two_read_controls_verified"] += 1
    deadlines = {str(t): {"two_read_constant_offset": sum(v <= t for v in original_times),
                          "three_read_affine_drift": sum(v <= t for v in times)} for t in plan["deadline_s"]}
    summary = {"affine_all_horizon_low_error": low_classes, "affine_all_horizon_high_error": high_classes,
               "three_read_witness_count": len(times), "three_read_time_range_s": [min(times), max(times)] if times else None,
               "three_read_no_wait": counts["three_read_without_wait"], "witness_counts_by_deadline_s": deadlines,
               "two_read_control_counts": control}
    record.need(sum(low_classes.values()) == offset_plan["source_cards"] and saved["summary"] == summary,
                "complete independently audited drift summary")
    return {"status": "PASS", "pairs_classified": sum(low_classes.values()), **counts, "summary": summary}
