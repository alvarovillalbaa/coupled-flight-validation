"""Audit the exact heat ledger and terminal separation using signed propagation."""

import argparse
from collections import Counter
from fractions import Fraction as Q
import sys

from run_balance import AMBIGUOUS, BASE, FINITE, bind, marker, record, recorded

sys.path.insert(0, str(BASE))
from check_peak import check_long_horizon, signed_observations
sys.path.pop(0)


def integrate_holds(holds, observed):
    end = sum(length for length, _ in holds)
    lo = hi = Q(0)
    for length, sign in holds:
        next_lag = end - length
        if sign:
            a, b = observed(end)[0]
            c, d = observed(next_lag)[0]
            lower, upper = a-d, b-c
            lo += lower if sign > 0 else -upper
            hi += upper if sign > 0 else -lower
        end = next_lag
    return lo, hi


def verify_wave(upper, duration, at, power, level, allowed):
    duration_list = upper["holds_from_start_s_and_sign"]
    record.need(all(sign in (-1, 0, 1) and Q(length) > 0 for length, sign in duration_list),
                "valid bounded power holds")
    holds = [(Q(length), sign) for length, sign in duration_list]
    time = sum(length for length, _ in holds)
    signed_energy = power * sum(x * sign for x, sign in holds)
    gross_heat = power * sum(x for x, sign in holds if sign)
    record.need(time == Q(upper["time_s"]) and signed_energy == 0
                and gross_heat == Q(upper["abs_sensor_port_heat_J"]), "exact zero net and absolute sensor heat")
    wait = upper["wait_s"]
    record.need(wait in allowed and sum(x for x,s in holds if not s) == wait,
                "registered intervening zero-power wait")
    old_end = Q(duration["time_bracket_s"][1])
    old_switch = duration["upper_time_switch_lag_s"]
    # The original sequence remains at the same lags from the final read.
    tail = [(old_end, 1)] if old_switch is None else [(old_end-Q(old_switch), -1), (Q(old_switch), 1)]
    prefix = holds[:-len(tail)]
    record.need(holds[-len(tail):] == tail and time >= old_end and len(prefix) in (0, 1, 2)
                and (not prefix or prefix[0][1] in (-1, 1))
                and (len(prefix) != 2 or prefix[1] == (Q(wait), 0)),
                "one preceding compensating pulse and the unchanged original witness")
    a,b = integrate_holds(holds, at)
    claimed_lo,claimed_hi = map(Q, upper["terminal_gain_interval_K_per_W"])
    record.need(min(a, claimed_lo) > level and max(a, claimed_lo) <= min(b,claimed_hi),
                "independent strict terminal separation")


def audit(plan, parent, baseline, cards, result, pin):
    record.need(result["version"] == plan["version"] and result["freeze_sha256"] == pin
                and result["reference_peak_W"] == parent["reference_peak_W"], "same balanced experiment and peak")
    power, scale = Q(parent["reference_peak_W"]), Q(parent["scale"])
    allowed = {0, *(2**i for i in range(plan["maximum_wait_power_of_two"]+1))}
    checker = check_long_horizon.independent()
    table = {eps: [] for eps in parent["error_budgets_K"]}
    counts = Counter()
    for (card, old_source), old, row in zip(cards, baseline["rows"], result["rows"], strict=True):
        record.need(card["parameter_index"] == row["parameter_index"] == old["parameter_index"] and
                    old_source["source_parameters_sha256"] == row["source_parameters_sha256"]
                    == old["source_parameters_sha256"], "same complete audited model cohort")
        model = tuple(Q(card["parameters"][name]) for name in record.NAMES)
        at = signed_observations(parent, model, (scale*model[0],*model[1:]), checker)
        step_lo, step_hi = map(Q, old["peak_step_gap_K_per_W"])
        for key, prior, case in zip(parent["error_budgets_K"], old["budgets"], row["budgets"], strict=True):
            level = 2*Q(key)/power
            inherited = FINITE if 2*step_lo > level else AMBIGUOUS if 2*step_hi <= level else None
            record.need(inherited is not None and inherited == prior["status"] == case["all_horizon_status"]
                        and prior["epsilon_K"] == key == case["epsilon_K"], "retained all-horizon inequality")
            counts["all_horizon_cases_checked"] += 1
            upper = case["upper_witness"]
            lower = case["fail_through_s"]
            if inherited == AMBIGUOUS:
                record.need(lower is None and upper is None, "excluded at every horizon")
            else:
                duration = prior["duration"]
                record.need(lower == duration["time_bracket_s"][0]
                            and Q(duration["lower_time_optimal_gain_upper_K_per_W"]) <= level,
                            "parent failure bound applies to the smaller input class")
                if upper:
                    verify_wave(upper, duration, at, power, level, allowed)
                    counts["balanced_witnesses_checked"] += 1
                else:
                    counts["open_finite_upper_bounds"] += 1
            table[key].append((lower, upper))
    deadlines = plan["deadlines_s"]
    independent = {}
    for epsilon, entries in table.items():
        passing = [upper for _,upper in entries if upper]
        independent[epsilon] = {
            "all_horizon_finite": sum(lower is not None for lower,_ in entries),
            "all_horizon_ambiguous": sum(lower is None for lower,_ in entries),
            "finite_upper_witnesses": len(passing),
            "without_wait": sum(upper["wait_s"] == 0 for upper in passing),
            "deadlines": {},
        }
        for deadline in deadlines:
            good = sum(Q(upper["time_s"]) <= deadline for upper in passing)
            bad = sum(lower is None or deadline <= lower for lower,_ in entries)
            independent[epsilon]["deadlines"][str(deadline)] = {
                "certified_pass": good, "certified_excluded": bad, "open": len(entries)-good-bad}
            counts["deadline_classifications_checked"] += len(entries)
    record.need(independent == result["summary"], "independent balanced deadlines")
    return {"status": "PASS", **counts}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    args = cli.parse_args()
    *inputs, freeze = bind()
    result = recorded(marker(freeze, args.freeze_sha256), args.study_sha256)
    report = audit(*inputs, result, args.freeze_sha256)
    print(record.encoded(report | {"study_sha256":args.study_sha256}).decode(), end="")


if __name__ == "__main__":
    main()
