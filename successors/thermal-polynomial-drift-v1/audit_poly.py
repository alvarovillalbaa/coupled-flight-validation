"""Rebuild polynomial moment cancellation and integrate the signed histories."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache
from math import prod

from audit_offset import chronological, overlaps
from audit_timing import check_long_horizon, integrate_holds, signed_observations
from run_offset import AMBIGUOUS, FINITE, OPEN, record


def weights_for(clocks):
    terms = [Q(1)/prod(t-u for u in clocks if u != t) for t in clocks]
    divisor = sum(abs(w) for w in terms)/2
    sign = 1 if terms[0] > 0 else -1
    return tuple(sign*w/divisor for w in terms)


def contrast(responses, weights, power):
    sides = [sorted((w*a,w*b)) for (a,b),w in zip(responses, weights, strict=True)]
    return tuple(power*sum(side) for side in zip(*sides, strict=True))


def gap(bounds):
    a,b = map(Q, bounds)
    record.need(a <= b, "ordered response bounds")
    return max(0,a,-b), max(-a,b)


def chronological_contrast(at, wave, signs, wait, power):
    clock = []
    responses = []
    history = []
    for polarity in signs:
        if history:
            history.append((wait,0))
        history.extend((d,polarity*s) for d,s in wave)
        clock.append(sum(d for d,_ in history))
        record.need(all(d >= 0 and s in (-1,0,1) for d,s in history) and sum(d*s for d,s in history) == 0,
                    "bounded signed power and zero net heat through the read")
        responses.append(integrate_holds(history, at))
    return clock, contrast(responses, weights_for(clock), power)


def pattern_bank(reads):
    weights = weights_for(tuple(Q(i) for i in range(reads)))
    bank = {}
    for bits in range(1 << (reads-1)):
        signs = (1, *(1 if bits & (1 << i) else -1 for i in range(reads-1)))
        terms = [Q(0)]*reads
        for i,s in enumerate(signs):
            for j in range(i,reads):
                terms[j-i] += s*weights[j]
        bank[signs] = terms
    return bank


def check_probes(study, degree, waits, at, wave, duration, independent_tail, bank, power, threshold, counts):
    reads = degree+2
    alt = tuple(1 if i%2 == 0 else -1 for i in range(reads))
    tries = study["wait_probes"]
    record.need(0 < len(tries) <= len(waits) and waits[:len(tries)] == [x[0] for x in tries],
                "all trials preserve the registered wait prefix")
    first = {}
    for wait, alt_bound, signs, best_bound, best_upper in tries:
        chosen = tuple(signs)
        record.need(chosen in bank, "registered polarity pattern")
        step = duration+wait
        clocks = [duration+i*step for i in range(reads)]
        weights = weights_for(clocks)
        record.need(sum(abs(w) for w in weights) == 2 and
                    all(sum(w*t**k for w,t in zip(weights,clocks,strict=True)) == 0 for k in range(degree+1)),
                    "exact bias moments and measurement error norm")
        tails = [independent_tail(i*step) for i in range(reads)]
        reference = {sig: contrast(tails, terms, power) for sig,terms in bank.items()}
        high, low = max(gap(b)[1] for b in reference.values()), max(gap(b)[0] for b in reference.values())
        best_low = gap(best_bound)[0]
        record.need(overlaps(reference[alt], alt_bound) and overlaps(reference[chosen], best_bound)
                    and best_low >= gap(alt_bound)[0] and low <= Q(best_upper)
                    and best_low <= high and Q(best_upper) >= gap(best_bound)[1],
                    "overlapping independent bounds on the retained polarity family")
        for name, polarity, enclosure in (("alternating",alt,alt_bound),("optimized_polarity",chosen,best_bound)):
            if name in first or gap(enclosure)[0] <= threshold:
                continue
            actual, direct = chronological_contrast(at, wave, polarity, wait, power)
            direct_low, _ = gap(direct)
            record.need(actual == clocks and overlaps(direct,enclosure) and direct_low > threshold,
                        "independent full-history strict discrimination")
            first[name] = (wait, clocks[-1])
            counts["witness_histories_verified"] += 1
        counts["wait_probes_verified"] += 1
        counts["polarity_patterns_enclosed"] += len(bank)
    modes = ("alternating","optimized_polarity")
    record.need(study["first_certified_wait_s"] == {m:first.get(m,(None,None))[0] for m in modes}
                and study["first_certified_end_s"] == {m:first.get(m,(None,None))[1] for m in modes}
                and (len(first) == len(modes) or len(tries) == len(waits))
                and (len(first) < len(modes) or tries[-1][0] == max(pair[0] for pair in first.values())),
                "first retained certificates and complete budget accounting")
    return first


def check_control(previous, archived, at, wave, power, threshold):
    wait, lo, hi = previous["wait_probes"][-1]
    times, direct = chronological_contrast(at, wave, (1,-1,1), wait, power)
    record.need(times == previous["read_times_s"] and overlaps(direct, (lo,hi))
                and gap(direct)[0] > threshold, "same strictly separating archived triplet")
    step = times[2]-times[1]
    weights = weights_for(times)
    record.need(sum(w*t*t for w,t in zip(weights,times,strict=True)) == step**2,
                "quadratic realizes the joint curvature sensitivity")
    critical = tuple((q-threshold)/step**2 for q in gap((lo,hi)))
    record.need(tuple(map(Q, archived)) == critical and critical[0] > 0, "exact critical curvature interval")
    return critical


def audit(plan, offset_plan, context, previous, study, marker):
    _, parent, inherited, cards, calibrated = context
    power, eps, high = map(Q, (parent["reference_peak_W"], offset_plan["epsilon_K"], offset_plan["high_error_control_K"]))
    scale = Q(parent["scale"])
    checker = check_long_horizon.independent()
    waits = [0, *(2**i for i in range(plan["maximum_wait_power_of_two"]+1))]
    banks = {str(d): pattern_bank(d+2) for d in plan["polynomial_degrees"]}
    checked = {d: [] for d in banks}
    classes, highs, counts = Counter(), Counter(), Counter()
    controls = {rate: Counter() for rate in plan["three_read_curvature_K_per_s2"]}
    record.need(all(study[k] == v for k,v in marker.items()), "same frozen polynomial outcome")
    for (card, identity), peak, terminal, old, row in zip(
            cards,inherited["rows"],calibrated["rows"],previous["rows"],study["rows"],strict=True):
        i,h = card["parameter_index"], identity["source_parameters_sha256"]
        record.need(all(x["parameter_index"] == i and x["source_parameters_sha256"] == h
                        for x in (peak,terminal,old,row)), "same independently audited thermal pair")
        lo,hi = map(Q, peak["peak_step_gap_K_per_W"])
        state = AMBIGUOUS if power*hi <= eps else FINITE if power*lo > eps else OPEN
        record.need(state == row["low_error_class"] == old["low_error_class"]
                    and power*hi <= high and row["high_error_class"] == AMBIGUOUS,
                    "same all-duration classes at both error budgets")
        classes[state] += 1
        highs[AMBIGUOUS] += 1
        if state != FINITE:
            record.need("polynomial" not in row and "critical_three_read_curvature_K_per_s2" not in row,
                        "no fictitious witness outside the finite set")
            continue
        model = tuple(Q(card["parameters"][k]) for k in record.NAMES)
        at = signed_observations(parent, model, (scale*model[0], *model[1:]), checker)
        prior = terminal["budgets"][0]
        duration, cert = prior["first_time_s"][1], prior["upper_certificate"]
        wave = chronological(duration, cert[4], cert[1])

        @cache
        def backward_lag(lag):
            return integrate_holds([*wave,(lag,0)], at)

        record.need(power*backward_lag(0)[0] > 2*eps and set(row["polynomial"]) == set(banks),
                    "independent limiting contrast and complete polynomial family")
        for d,bank in banks.items():
            first = check_probes(row["polynomial"][d], int(d), waits, at, wave, duration,
                                 backward_lag, bank, power, 4*eps, counts)
            checked[d].append(first)
        backward_lag.cache_clear()
        a,b = check_control(old["three_reads"], row["critical_three_read_curvature_K_per_s2"], at, wave, power, 4*eps)
        for rate in controls:
            q = Q(rate)
            controls[rate]["separated" if q < a else "overlap" if q >= b else "unresolved"] += 1
        counts["three_read_controls_verified"] += 1
    summary = {"low_error_all_horizon": classes, "high_error_all_horizon": highs,
               "curvature_controls": controls, "by_degree": {}}
    for degree,results in checked.items():
        card = summary["by_degree"][degree] = {}
        for mode in ("alternating","optimized_polarity"):
            times = sorted(x[mode][1] for x in results if mode in x)
            card[mode] = {"witnesses":len(times), "range_s":[times[0],times[-1]] if times else None,
                          "zero_wait":sum(mode in x and x[mode][0] == 0 for x in results),
                          "by_deadline_s": {str(t):sum(v <= t for v in times) for t in plan["deadline_s"]}}
        card["earlier_optimized_witnesses"] = sum("optimized_polarity" in x and
            ("alternating" not in x or x["optimized_polarity"][1] < x["alternating"][1]) for x in results)
    record.need(sum(classes.values()) == offset_plan["source_cards"] and study["summary"] == summary,
                "independently recomputed whole-card summary")
    return {"status":"PASS", "pairs_classified":sum(classes.values()), **counts, "summary":summary}
