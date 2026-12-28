"""Screen fixed balanced schedules across the archived thermal pairs."""

import argparse
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("thermal-polynomial-drift-v1")
sys.path.insert(0, str(PARENT))
import run_poly as poly
from run_poly import AMBIGUOUS, FINITE, amplitude, interval, observations, record

RECEIPT = OWNER / "docs/results/2026/12-02/thermal-polynomial-drift-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_common.py", "audit_common.py", "tests/test_common.py")


def bind():
    plan = record.load(HERE / "protocol.json")
    pin = plan["predecessor_receipt_sha256"]
    record.need(record.sha(RECEIPT) == pin, "pinned polynomial drift receipt")
    receipt = record.load(RECEIPT)
    record.need(receipt["status"] == receipt["independent_audit"]["status"] == "PASS"
                and all(record.sha(record.child(OWNER, path)) == h for path, h in receipt["files_sha256"].items()),
                "verified polynomial drift predecessor files")
    previous, offset, context, _, previous_method = poly.bind()
    freeze, result = PARENT / "freeze.json", PARENT / "results/study.json"
    record.need(record.sha(freeze) == receipt["freeze_sha256"] and record.load(freeze) == previous_method
                and record.sha(result) == receipt["study_sha256"], "pinned polynomial drift method and capture")
    record.need(plan["polynomial_degrees"] == previous["polynomial_degrees"]
                and plan["per_run_deadline_s"] in previous["deadline_s"]
                and plan["source_cards"] == offset["source_cards"]
                and plan["epsilon_K"] == offset["epsilon_K"]
                and plan["high_error_control_K"] == offset["high_error_control_K"]
                and Q(plan["reference_peak_W"]) == Q(context[1]["reference_peak_W"]),
                "unchanged sources and error conditions")
    method = {"version": plan["version"], "predecessor_receipt_sha256": pin,
              "files_sha256": {p: record.sha(HERE / p) for p in FILES}}
    return plan, context, record.load(result), method


def catalogue(plan, degree):
    reads = degree + 2
    schedules = []
    for duration in plan["block_durations_s"]:
        record.need(duration > 0 and duration % 2 == 0, "positive even block duration")
        for multiplier in plan["wait_in_block_lengths"]:
            wait = multiplier * duration
            end = reads * duration + (reads - 1) * wait
            if end <= plan["per_run_deadline_s"]:
                schedules.append({"block_s": duration, "wait_s": wait, "end_s": end})
    return schedules


def summarize(schedules, rows, eps, budgets):
    columns = tuple(zip(*(bounds for _, bounds in rows), strict=True))
    lower_masks, upper_masks = (tuple(sum(1 << i for i, pair in enumerate(column) if pair[side] > eps)
                                     for column in columns) for side in range(2))

    def score(selection):
        certain = possible = 0
        for j in selection:
            certain |= lower_masks[j]
            possible |= upper_masks[j]
        critical = [min(max(columns[j][i][side] for j in selection) for i in range(len(rows)))
                    for side in range(2)]
        return {"schedule_indices": selection, "run_time_s": sum(schedules[j]["end_s"] for j in selection),
                "coverage": [certain.bit_count(), possible.bit_count()], "critical_halfwidth_K": critical}

    def choose(scores, objective):
        champion = min(scores, key=lambda s: (-s[objective][0], s["run_time_s"], s["schedule_indices"]))
        return champion | {"optimal_interval": [champion[objective][0], max(s[objective][1] for s in scores)]}

    indices = range(len(schedules))
    singles = [score((j,)) for j in indices]
    sizes = {str(n): [score(selection) for selection in combinations(indices, n)] for n in budgets if n > 1}
    sizes["1"] = singles
    return {
        "single_schedule_scores": singles,
        "by_schedule_budget": {
            str(budget): {objective: choose([s for n in range(1, budget+1) for s in sizes[str(n)]], objective)
                          for objective in ("coverage", "critical_halfwidth_K")}
            for budget in budgets
        },
        "full_catalogue": score(tuple(indices)),
    }


def evaluate(plan, context, previous, marker):
    _, thermal, _, cards, _ = context
    scale, power, eps = map(Q, (thermal["scale"], plan["reference_peak_W"], plan["epsilon_K"]))
    schedules = {d: catalogue(plan, d) for d in plan["polynomial_degrees"]}
    weights = {d: poly.polarities(d+2)[tuple((-1)**i for i in range(d+2))] for d in schedules}
    matrix = {d: [] for d in schedules}
    excluded = []
    for (card, identity), old in zip(cards, previous["rows"], strict=True):
        index, pin = card["parameter_index"], identity["source_parameters_sha256"]
        record.need(index == old["parameter_index"] and pin == old["source_parameters_sha256"]
                    and old["high_error_class"] == AMBIGUOUS, "same thermal pair and high-error obstruction")
        pair = [index, pin]
        if old["low_error_class"] == AMBIGUOUS:
            excluded.append(pair)
            continue
        record.need(old["low_error_class"] == FINITE and set(old["polynomial"]) == set(map(str, schedules)),
                    "same candidate set with predecessor witnesses")
        model = tuple(Q(card["parameters"][k]) for k in record.NAMES)
        at = observations(thermal, model, (scale*model[0], *model[1:]))

        @cache
        def tail(duration, lag):
            wave = ((duration//2, 1), (duration//2, -1))
            return interval(at, wave, lag)

        for d, group in schedules.items():
            bounds = []
            for entry in group:
                duration, wait = entry["block_s"], entry["wait_s"]
                tails = [tail(duration, i*(duration+wait)) for i in range(d+2)]
                bounds.append(tuple(x/4 for x in amplitude(*poly.bound(tails, weights[d], power))))
            matrix[d].append([pair, bounds])
        tail.cache_clear()
        at.cache_clear()
    record.need(len(cards) == plan["source_cards"], "complete source card inventory")
    return marker | {
        "excluded_at_nominal_error": excluded,
        "high_error_obstructions": len(cards),
        "degrees": {
            str(d): {"schedules": group, "rows": matrix[d],
                     "summary": summarize(group, matrix[d], eps, plan["maximum_selected_schedules"])}
            for d,group in schedules.items()
        },
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, context, previous, method = bind()
    if args.action == "seal":
        record.need(not OUT.exists() and not FREEZE.exists(), "fresh common readout successor")
        record.write(FREEZE, method)
        print(record.sha(FREEZE))
        return
    record.need(record.sha(FREEZE) == args.freeze_sha256 and record.load(FREEZE) == method,
                "pinned common readout method")
    marker = {"version": method["version"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        record.write(first, marker)
        record.write(result, evaluate(plan, context, previous, marker))
        print(record.sha(result))
        return
    record.need(record.load(first) == marker and record.sha(result) == args.study_sha256,
                "pinned first common readout result")
    if args.action == "replay":
        record.need(result.read_bytes() == record.encoded(evaluate(plan, context, previous, marker)),
                    "byte-identical common readout replay")
        print(args.study_sha256)
    else:
        from audit_common import audit
        checked = audit(plan, context, previous, record.load(result), marker)
        sys.stdout.buffer.write(record.encoded(checked | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
