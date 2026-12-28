"""Recompute certified terminal inequalities with the independent state solver."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from math import ceil
import sys

from run_timing import AMBIGUOUS, BASE, FINITE, bind, claim, record, recorded

sys.path.insert(0, str(BASE))
from audit_balance import check_long_horizon, integrate_holds, signed_observations, verify_wave
sys.path.pop(0)


def check_endpoint(at, certificate, time, target, passing, capacity, conductance, peak):
    kind, direction, a, b, cut, published_low, published_high = certificate
    a, b, cut, published_low, published_high = map(Q, (a, b, cut, published_low, published_high))
    half = Q(time, 2)
    record.need(direction in (-1, 1) and 0 <= a <= cut <= b <= half and cut in (a, b) and
                published_low <= published_high, "valid held interval certificate")

    def slope(x):
        (_, _), (lo, hi) = at(x)
        return (lo, hi) if direction == 1 else (-hi, -lo)

    def integral(x):
        holds = [(half-x, -direction), (half, direction), (x, -direction)]
        record.need(sum(d for d, _ in holds) == time and
                    sum(d*s for d, s in holds) == 0, "balanced chronological holds")
        return integrate_holds(holds, at)

    independent_low = integral(cut)[0]
    if kind == "unrestricted":
        independent_high = 2*peak - at(time)[0][0]
    else:
        record.need(slope(half)[0] > 0, "certified median sign")
        record.need(slope(a+half)[0] >= slope(a)[1], "left derivative sign")
        if kind == "interior":
            record.need(slope(b+half)[1] <= slope(b)[0], "right derivative sign")
        else:
            record.need((kind == "edge" and a == b == half) or
                        (kind == "edge_bracket" and b == half), "maximizing boundary")
        initial_rate = conductance / capacity**2
        early = min(initial_rate, Q(1)/(capacity*a)) if a else initial_rate
        late = min(initial_rate, Q(1)/(capacity*(a+half)))
        independent_high = max(integral(a)[1], integral(b)[1]) + (early+late)*(b-a)**2/4
    if passing:
        record.need(min(independent_low, published_low) > target, "independent strict separation")
    else:
        record.need(max(independent_high, published_high) <= target, "independent exclusion through lower time")
    record.need(max(independent_low, published_low) <= min(independent_high, published_high),
                "overlapping independently enclosed gains")


def audit(plan, parent, parent_plan, unrestricted, balanced, cards, result, pin):
    record.need(result["status"] == "PASS" and result["version"] == plan["version"] and
                result["freeze_sha256"] == pin and result["reference_peak_W"] == parent["reference_peak_W"],
                "same balanced timing experiment")
    power, scale = Q(parent["reference_peak_W"]), Q(parent["scale"])
    allowed = {0, *(1 << i for i in range(parent_plan["maximum_wait_power_of_two"] + 1))}
    signed_solver = check_long_horizon.independent()
    counts = Counter()
    all_times = {eps: [] for eps in parent["error_budgets_K"]}
    unknowns = dict.fromkeys(all_times, 0)
    for (card, prior), signed, old, row in zip(cards, unrestricted["rows"], balanced["rows"],
                                               result["rows"], strict=True):
        record.need(card["parameter_index"] == signed["parameter_index"] == old["parameter_index"]
                    == row["parameter_index"] and prior["source_parameters_sha256"] ==
                    signed["source_parameters_sha256"] == old["source_parameters_sha256"] ==
                    row["source_parameters_sha256"], "unchanged audited pair and inputs")
        model = tuple(Q(card["parameters"][name]) for name in record.NAMES)
        at = signed_observations(parent, model, (scale*model[0], *model[1:]), signed_solver)
        small_peak, peak = map(Q, signed["peak_step_gap_K_per_W"])
        for eps, original, previous, case in zip(all_times, signed["budgets"], old["budgets"], row["budgets"], strict=True):
            level = 2*Q(eps)/power
            record.need(eps == original["epsilon_K"] == previous["epsilon_K"] == case["epsilon_K"],
                        "unchanged reading error")
            status = case["all_horizon_status"]
            record.need(status == original["status"] == previous["all_horizon_status"], "same all-horizon class")
            times, low, high = (case[name] for name in ("first_time_s", "lower_certificate", "upper_certificate"))
            tests = case["unresolved_test_s"]
            if status == AMBIGUOUS:
                record.need(2*peak <= level and times is low is high is None and not tests,
                            "audited unrestricted exclusion also excludes every balanced waveform")
                counts["inherited_all_horizon_exclusions"] += 1
                continue
            record.need(status == FINITE and 2*small_peak > level, "audited finite separation class")
            a, b = times
            witness = previous["upper_witness"]
            limit = ceil(Q(witness["time_s"]))
            record.need(previous["fail_through_s"] <= a < b <= limit and tests == sorted(set(tests)) and
                        all(previous["fail_through_s"] <= t <= limit for t in tests), "valid first-time bracket")
            if low:
                check_endpoint(at, low, a, level, False, model[2], model[4], peak)
            else:
                mode_left = Q(signed["mode_bracket_s"][0])
                q_min, q_max = at(a)[0]
                cap = q_max if a <= mode_left else 2*peak - q_min
                record.need(a == previous["fail_through_s"] and cap <= level, "inherited lower exclusion")
            if high:
                check_endpoint(at, high, b, level, True, model[2], model[4], peak)
            else:
                record.need(b == limit, "inherited upper witness time with possible zero-power prefix")
                verify_wave(witness, original["duration"], at, power, level, allowed)
            counts["audited_lower_inequalities"] += 1
            counts["audited_upper_inequalities"] += 1
            if low and high:
                counts["fully_optimized_brackets"] += 1
            all_times[eps].append((a, b))
            unknowns[eps] += len(tests)

    for eps, entries in all_times.items():
        total = len(cards)
        starts, stops = zip(*entries, strict=True) if entries else ([], [])
        sub = result["summary"][eps]
        widths = [b-a for a, b in entries]
        record.need(sub["finite"] == len(entries) and sub["all_horizon_ambiguous"] == total-len(entries) and
                    sub["earliest_bracket_s"] == ([min(starts), min(stops)] if entries else None) and
                    sub["last_bracket_s"] == ([max(starts), max(stops)] if entries else None) and
                    sub["widest_bracket_s"] == max(widths, default=None) and
                    sub["bracket_width_at_most_goal"] == sum(d <= plan["precision_goal_s"] for d in widths) and
                    sub["indeterminate_time_evaluations"] == unknowns[eps], "independent aggregate of certified times")
        table = {}
        for label in balanced["summary"][eps]["deadlines"]:
            deadline = int(label)
            passed = sum(t <= deadline for t in stops)
            open_count = sum(a < deadline < b for a, b in entries)
            table[label] = {"certified_pass": passed, "certified_excluded": total-passed-open_count, "open": open_count}
            counts["deadline_cases_checked"] += total
        record.need(table == sub["deadlines"], "independently aggregated deadline results")
    return {"status": "PASS", **counts}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    args = cli.parse_args()
    *inputs, freeze = bind()
    result = recorded(claim(freeze, args.freeze_sha256), args.study_sha256)
    report = audit(*inputs, result, args.freeze_sha256)
    print(record.encoded(report | {"study_sha256": args.study_sha256}).decode(), end="")


if __name__ == "__main__":
    main()
