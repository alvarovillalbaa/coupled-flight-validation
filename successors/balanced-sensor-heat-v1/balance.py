"""Build and certify heat-balanced waveforms from signed step witnesses."""

from collections import Counter
from fractions import Fraction as Q
from itertools import accumulate


def original_wave(duration):
    total = Q(duration["time_bracket_s"][1])
    end = duration["upper_time_switch_lag_s"]
    if end is None:
        return [(total, 1)]
    end = Q(end)
    return [(total-end, -1), (end, 1)]


def compensate(holds, wait):
    imbalance = sum(duration*sign for duration, sign in holds)
    if not imbalance:
        return holds
    early = [(abs(imbalance), -1 if imbalance > 0 else 1)]
    return early + ([(Q(wait), 0)] if wait else []) + holds


def gain_interval(holds, observed):
    coefficients = Counter()
    lengths, signs = zip(*reversed(holds), strict=True)
    lags = list(accumulate(lengths, initial=Q(0)))
    for a, b, sign in zip(lags[:-1], lags[1:], signs, strict=True):
        coefficients[b] += sign
        coefficients[a] -= sign
    lo = hi = Q(0)
    for lag, coeff in coefficients.items():
        if coeff:
            first, last = observed(lag)[0]
            lo += coeff * (first if coeff > 0 else last)
            hi += coeff * (last if coeff > 0 else first)
    return lo, hi


def witness(duration, peak, target, observed, max_power):
    original = original_wave(duration)
    for wait in (0, *(1 << i for i in range(max_power + 1))):
        holds = compensate(original, wait)
        bounds = gain_interval(holds, observed)
        if bounds[0] > target:
            total = sum(dt for dt, _ in holds)
            return {"holds_from_start_s_and_sign": holds, "wait_s": wait, "time_s": total,
                    "abs_sensor_port_heat_J": peak * sum(dt*abs(sign) for dt, sign in holds),
                    "terminal_gain_interval_K_per_W": bounds}
    return None


def summarize(rows, deadlines):
    table = {}
    for row in rows:
        for case in row["budgets"]:
            eps = case["epsilon_K"]
            report = table.setdefault(eps, {
                "all_horizon_finite": 0, "all_horizon_ambiguous": 0, "finite_upper_witnesses": 0, "without_wait": 0,
                "deadlines": {str(t): dict.fromkeys(("certified_pass", "certified_excluded", "open"), 0) for t in deadlines},
            })
            upper = case["upper_witness"]
            lower = case["fail_through_s"]
            report["all_horizon_finite" if lower is not None else "all_horizon_ambiguous"] += 1
            if upper:
                report["finite_upper_witnesses"] += 1
                report["without_wait"] += upper["wait_s"] == 0
            for t in deadlines:
                status = ("certified_pass" if upper and Q(upper["time_s"]) <= t else
                          "certified_excluded" if lower is None or lower >= t else "open")
                report["deadlines"][str(t)][status] += 1
    return table
