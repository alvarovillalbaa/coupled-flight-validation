"""Audit solver agreement and compare the joined grid against matched controls."""

from collections import Counter

from audit_delay import ledger_residual, stable
from run_delay import NATIVE_FIELDS, require, simulate, variants
from transport import HistoryCommand


def motion_residual(run, zero, card):
    a, b = run["final"], zero["final"]
    effective_height = a["z_m"] - b["z_m"] + card["motion_tau_s"] * (a["vz_m_s"] - b["vz_m_s"])
    shaft_height = (a["shaft_J"] - b["shaft_J"]) / (card["mass_kg"] * card["gravity_m_s2"])
    return abs(effective_height - shaft_height)


def audit(plan, card, cases, comparator, original, extension):
    grid = tuple(variants(plan | {"transport_delay_s": plan["joined_transport_delay_s"]}))
    dt = plan["cross_code_step_s"]
    threshold = plan["tracking_increment_threshold_m"]
    count = Counter()
    by_arm, by_family = {}, {}
    first = {policy: Counter() for policy in plan["positive_delay_policies"]}
    maximum_balance = maximum_motion = 0.0
    for case, before, added in zip(cases, original["rows"], extension["rows"], strict=True):
        require(all(case[k] == before[k] == added[k] for k in ("scenario_id", "world", "family")), "unchanged matched roster")
        require(before["arms"][0] == added["arms"][0], "literal repeated control")
        arms = {(a["delay_s"], a["policy"]): a["runs"] for a in before["arms"] + added["arms"][1:]}
        require(tuple(sorted(arms)) == grid and len(before["arms"]) + len(added["arms"]) == len(grid) + 1,
                "one record per registered method")
        zero = None
        first_case = {}
        previous = {}
        for lag, policy in grid:
            coarse, fine = arms[lag, policy]
            count["scheduled_rk4_runs"] += 2
            require([coarse["step_s"], fine["step_s"]] == plan["physics_step_s"], "registered RK4 steps")
            require(all(r["status"] in ("failed", "valid") for r in (coarse, fine)), "record disposition")
            key = f"{lag}/{policy}"
            totals = by_arm.setdefault(key, Counter())
            family = by_family.setdefault(case["family"], {}).setdefault(key, Counter())
            if any(r["status"] == "failed" for r in (coarse, fine)):
                for tally in (totals, family):
                    tally["unresolved_failure"] += 1
                count["failed_rk4_runs"] += sum(r["status"] == "failed" for r in (coarse, fine))
                continue
            reconstructed = simulate(case, card, lag, policy, dt, transport=HistoryCommand)
            require(all(fine[k] == v for k, v in reconstructed.items()), "issue-time replay matches FIFO implementation")
            ref = simulate(case, card, lag, policy, dt, transport=HistoryCommand, reference=True)
            runs = (coarse, fine, ref)
            count["fine_command_tapes_checked"] += 1
            count["heun_comparisons"] += 1
            balance = max(ledger_residual(r, case, card) for r in runs)
            require(balance <= 1e-10, "electrical, thermal and charge balances")
            maximum_balance = max(maximum_balance, balance)
            decision = stable([r["completion"] for r in runs])
            if lag == 0:
                require(all(fine[k] == comparator[case["scenario_id"]][k] for k in NATIVE_FIELDS), "archived zero-delay match")
                zero = runs
                count["native_zero_comparisons_passed"] += 1
            if policy == "local_neutral":
                require(all(r["fallback_non_neutral_request_integral_m"] == 0 for r in runs), "applied neutral during fallback")
                fifo = previous.get(lag)
                if fifo is not None and not fifo["fallback_ticks"] and not fine["fallback_ticks"]:
                    require(fifo == fine, "fallback is the only policy difference")
                    count["nonfallback_policy_controls"] += 1
            else:
                previous[lag] = fine
            for tally in (totals, family):
                tally[decision] += 1
                tally["fallback_cases"] += int(fine["fallback_ticks"] > 0)
                tally["non_neutral_fallback_cases"] += int(fine["fallback_non_neutral_request_integral_m"] > 0)
            totals["max_non_neutral_fallback_request_m"] = max(totals["max_non_neutral_fallback_request_m"],
                                                                fine["fallback_non_neutral_request_integral_m"])
            if zero is None:
                continue
            deltas = [r["tracking_rmse_m"] - z["tracking_rmse_m"] for r, z in zip(runs, zero)]
            state = ("above" if min(deltas) > threshold else "at_or_below" if max(deltas) <= threshold else "mixed")
            control = stable([r["completion"] for r in zero])
            for tally in (totals, family):
                tally[state] += 1
                tally["stable_completion_losses"] += int(control == "complete" and decision == "incomplete")
                tally["stable_completion_gains"] += int(control == "incomplete" and decision == "complete")
            totals["max_fine_tracking_increment_m"] = max(totals.get("max_fine_tracking_increment_m", deltas[1]), deltas[1])
            totals["min_fine_tracking_increment_m"] = min(totals.get("min_fine_tracking_increment_m", deltas[1]), deltas[1])
            if state == "above":
                first_case.setdefault(policy, lag)
            if lag:
                for run, baseline in zip(runs, zero):
                    if run["elapsed_s"] != baseline["elapsed_s"]:
                        count["unequal_duration_motion_pairs"] += 1
                        continue
                    closure = motion_residual(run, baseline, card)
                    require(closure <= plan["motion_balance_tolerance_m"], "paired shaft and vertical-motion balance")
                    maximum_motion = max(maximum_motion, closure)
                    count["equal_duration_motion_pairs"] += 1
        for policy in first:
            first[policy][str(first_case.get(policy, "no_agreed_exceedance"))] += 1
    require(count["scheduled_rk4_runs"] == 2 * len(cases) * len(grid), "joined scheduled denominator")
    require(count["failed_rk4_runs"] == original["counts"]["failed"] + extension["counts"]["failed"],
            "joined failure denominator")
    return {
        "status": "PASS",
        "counts": dict(count),
        "tracking_increment_threshold_m": threshold,
        "first_agreed_exceedance_s": first,
        "by_arm": by_arm,
        "by_family": by_family,
        "maximum_motion_balance_residual_m": maximum_motion,
        "maximum_normalized_balance_residual": maximum_balance,
    }
