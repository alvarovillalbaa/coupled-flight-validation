"""Seal, capture or replay first separating time under zero net sensor heat."""

import argparse
from fractions import Fraction as Q
from math import ceil
from pathlib import Path
import sys

from proposal import searcher
from window import bracket, certify


HERE = Path(__file__).resolve().parent
BASE = HERE.with_name("balanced-sensor-heat-v1")
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
METHOD = ("README.md", "protocol.json", "proposal.py", "window.py", "run_timing.py",
          "audit_timing.py", "tests/test_timing.py")

sys.path.insert(0, str(BASE))
from run_balance import AMBIGUOUS, FINITE, bind as bind_parent, observations, record
sys.path.pop(0)


def bind():
    plan = record.load(HERE / "protocol.json")
    receipt_path = HERE.parents[1] / "docs/results/2026/11-27/balanced-sensor-heat-verification.json"
    record.need(record.sha(receipt_path) == plan["parent_receipt_sha256"], "pinned balanced witness receipt")
    receipt = record.load(receipt_path)
    record.need(receipt["status"] == "PASS" and all(
        record.sha(record.child(HERE.parents[1], name)) == digest
        for name, digest in receipt["files_sha256"].items()), "unchanged balanced witness evidence")
    parent_plan, parent, unrestricted, cards, parent_freeze = bind_parent()
    balanced = record.load(BASE / "results/study.json")
    audit = record.load(BASE / "results/audit.json")
    record.need(record.load(BASE / "freeze.json") == parent_freeze and
                receipt["freeze_sha256"] == balanced["freeze_sha256"] == record.sha(BASE / "freeze.json") and
                balanced["status"] == audit["status"] == "PASS" and
                audit["study_sha256"] == record.sha(BASE / "results/study.json") and
                balanced["summary"] == receipt["primary"]["error_budget_results"] and
                len(cards) == len(balanced["rows"]) == plan["source_cards"], "audited balanced matrix")
    freeze = {"version": plan["version"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "files_sha256": {name: record.sha(HERE / name) for name in METHOD}}
    return plan, parent, parent_plan, unrestricted, balanced, cards, freeze


def claim(freeze, pin):
    record.need(record.sha(FREEZE) == pin and record.load(FREEZE) == freeze, "externally pinned timing method")
    return {"version": freeze["version"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(marker, pin):
    path = OUT / "study.json"
    record.need(record.load(OUT / "first-attempt.json") == marker, "exclusive timing capture")
    record.need(record.sha(path) == pin, "externally pinned timing outcome")
    return record.load(path)


def deadlines(rows, plan, balanced):
    result = {}
    for eps, old in balanced["summary"].items():
        durations = [case["first_time_s"] for row in rows for case in row["budgets"]
                     if case["epsilon_K"] == eps and case["first_time_s"]]
        candidates = [case for row in rows for case in row["budgets"] if case["epsilon_K"] == eps]
        table = {}
        for key in old["deadlines"]:
            t = int(key)
            yes = sum(hi <= t for _, hi in durations)
            no = len(rows) - len(durations) + sum(lo >= t for lo, _ in durations)
            table[key] = {"certified_pass": yes, "certified_excluded": no, "open": len(rows)-yes-no}
        result[eps] = {
            "finite": len(durations),
            "all_horizon_ambiguous": len(rows)-len(durations),
            "bracket_width_at_most_goal": sum(hi-lo <= plan["precision_goal_s"] for lo, hi in durations),
            "widest_bracket_s": max((hi-lo for lo, hi in durations), default=None),
            "earliest_bracket_s": [min(lo for lo, _ in durations), min(hi for _, hi in durations)] if durations else None,
            "last_bracket_s": [max(lo for lo, _ in durations), max(hi for _, hi in durations)] if durations else None,
            "indeterminate_time_evaluations": sum(len(x["unresolved_test_s"]) for x in candidates),
            "deadlines": table,
        }
    return result


def compute(plan, parent, _parent_plan, unrestricted, balanced, cards, pin):
    power, scale = Q(parent["reference_peak_W"]), Q(parent["scale"])
    grid = 1 << plan["window_grid_bits"]
    rows = []
    for (card, source), old, old_balanced in zip(cards, unrestricted["rows"], balanced["rows"], strict=True):
        index = card["parameter_index"]
        digest = source["source_parameters_sha256"]
        record.need(index == old["parameter_index"] == old_balanced["parameter_index"] and
                    digest == old["source_parameters_sha256"] == old_balanced["source_parameters_sha256"],
                    "retained pair identity")
        model = tuple(Q(card["parameters"][name]) for name in record.NAMES)
        alt = (scale*model[0], *model[1:])
        peak = Q(old["peak_step_gap_K_per_W"][1])
        budgets = []
        for eps, prior in zip(parent["error_budgets_K"], old_balanced["budgets"], strict=True):
            status = prior["all_horizon_status"]
            record.need(eps == prior["epsilon_K"] and status in (FINITE, AMBIGUOUS), "retained settled budget")
            times = lower = upper = None
            uncertain = []
            if status == FINITE:
                at = observations(parent, model, alt)
                propose = searcher(model, alt, grid)
                target = 2*Q(eps)/power
                lower_t, upper_t = prior["fail_through_s"], ceil(Q(prior["upper_witness"]["time_s"]))
                times, lower, upper, uncertain = bracket(
                    target, lower_t, upper_t, propose,
                    lambda time: certify(time, at, model, peak, target, propose(time)[0], plan))
            budgets.append({"epsilon_K": eps, "all_horizon_status": status, "first_time_s": times,
                            "lower_certificate": lower, "upper_certificate": upper, "unresolved_test_s": uncertain})
        rows.append({"parameter_index": index, "source_parameters_sha256": digest, "budgets": budgets})
    return {"status": "PASS", "version": plan["version"], "freeze_sha256": pin,
            "reference_peak_W": parent["reference_peak_W"], "rows": rows,
            "summary": deadlines(rows, plan, balanced)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("seal", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, freeze = bind()
    if args.mode == "seal":
        record.need(not OUT.exists() and not FREEZE.exists(), "unused timing version")
        record.write(FREEZE, freeze)
        print(record.sha(FREEZE))
        return
    marker = claim(freeze, args.freeze_sha256)
    if args.mode == "capture":
        OUT.mkdir()
        record.write(OUT / "first-attempt.json", marker)
    else:
        recorded(marker, args.study_sha256)
    result = compute(*inputs, args.freeze_sha256)
    path = OUT / "study.json"
    if args.mode == "capture":
        record.write(path, result)
    else:
        record.need(path.read_bytes() == record.encoded(result), "byte-identical timing replay")
    print(record.sha(path))


if __name__ == "__main__":
    main()
