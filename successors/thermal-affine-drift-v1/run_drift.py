"""Certify a balanced three-read design invariant to affine sensor drift."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PREVIOUS = HERE.with_name("thermal-offset-cancellation-v1")
sys.path.insert(0, str(PREVIOUS))
import run_offset as offset
from run_offset import AMBIGUOUS, FINITE, holds, interval, observations, record

RECEIPT = OWNER / "docs/results/2026/12-02/thermal-offset-cancellation-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_drift.py", "audit_drift.py")


def bind():
    plan = record.load(HERE / "protocol.json")
    record.need(record.sha(RECEIPT) == plan["offset_receipt_sha256"], "pinned offset receipt")
    proof = record.load(RECEIPT)
    record.need(proof["status"] == proof["independent_audit"]["status"] == "PASS"
                and all(record.sha(record.child(OWNER, p)) == pin for p, pin in proof["files_sha256"].items()),
                "verified offset evidence")
    offset_plan, context, method = offset.bind()
    freeze, outcome = PREVIOUS / "freeze.json", PREVIOUS / "results/study.json"
    record.need(record.sha(freeze) == proof["freeze_sha256"] and record.load(freeze) == method
                and record.sha(outcome) == proof["study_sha256"], "pinned offset experiment")
    freeze_method = {"version": plan["version"], "offset_receipt_sha256": plan["offset_receipt_sha256"],
                     "files_sha256": {p: record.sha(HERE / p) for p in FILES}}
    return plan, offset_plan, context, record.load(outcome), freeze_method


def amplitude(low, high):
    return max(0, low, -high), max(high, -low)


def triplet(at, wave, duration, waits, power, threshold):
    g = interval(at, wave)
    record.need(power*g[0] > threshold/2 and sum(d*s for d, s in wave) == 0,
                "inherited calibrated witness remains strictly separating")
    trials = []
    for wait in waits:
        step = duration+wait
        h = interval(at, wave, step)
        j = interval(at, wave, 2*step)
        lower = power * (4*g[0]-3*h[1]+j[0])/2
        upper = power * (4*g[1]-3*h[0]+j[1])/2
        trials.append([wait, lower, upper])
        if amplitude(lower, upper)[0] > threshold:
            return {"read_times_s": [duration, duration+step, duration+2*step], "wait_probes": trials}
    return {"read_times_s": None, "wait_probes": trials}


def summarize(plan, rows):
    controls = {rate: Counter() for rate in plan["two_read_drift_rate_K_per_s"]}
    deadlines = {str(t): {"two_read_constant_offset": 0, "three_read_affine_drift": 0} for t in plan["deadline_s"]}
    finish = []
    for row in rows:
        if "three_reads" not in row:
            continue
        end = row["three_reads"]["read_times_s"]
        old = row["two_read_control"]
        if end:
            finish.append(end[-1])
        a, b = old["critical_rate_K_per_s"]
        for rate in controls:
            d = Q(rate)
            controls[rate]["separated" if d < a else "overlap" if d >= b else "unresolved"] += 1
        for time, counts in deadlines.items():
            counts["two_read_constant_offset"] += old["read_times_s"][-1] <= int(time)
            counts["three_read_affine_drift"] += end is not None and end[-1] <= int(time)
    return {"affine_all_horizon_low_error": Counter(row["low_error_class"] for row in rows),
            "affine_all_horizon_high_error": Counter(row["high_error_class"] for row in rows),
            "three_read_witness_count": len(finish), "three_read_time_range_s": [min(finish), max(finish)] if finish else None,
            "three_read_no_wait": sum(bool(r.get("three_reads")) and r["three_reads"]["read_times_s"] is not None
                                      and r["three_reads"]["wait_probes"][-1][0] == 0 for r in rows),
            "witness_counts_by_deadline_s": deadlines, "two_read_control_counts": controls}


def evaluate(plan, offset_plan, context, previous, marker):
    _, parent, inherited, cards, calibrated = context
    power, eps, high = map(Q, (parent["reference_peak_W"], offset_plan["epsilon_K"], offset_plan["high_error_control_K"]))
    scale = Q(parent["scale"])
    waits = [0, *(2**i for i in range(plan["maximum_wait_power_of_two"]+1))]
    rows = []
    for (card, ident), peak, terminal, old in zip(cards, inherited["rows"], calibrated["rows"], previous["rows"], strict=True):
        index, pin = card["parameter_index"], ident["source_parameters_sha256"]
        record.need(all(p["parameter_index"] == index and p["source_parameters_sha256"] == pin for p in (peak, terminal, old)),
                    "same source pair across frozen roles")
        level, high_class = [offset.classification(peak["peak_step_gap_K_per_W"], 2*x/power) for x in (eps, high)]
        record.need(level == old["opposite_blocks"]["status"] and high_class == AMBIGUOUS,
                    "same global bounds across offset classes")
        row = {"parameter_index": index, "source_parameters_sha256": pin,
               "low_error_class": level, "high_error_class": high_class}
        if level == FINITE:
            model = tuple(Q(card["parameters"][k]) for k in record.NAMES)
            at = observations(parent, model, (scale*model[0], *model[1:]))
            prior = terminal["budgets"][0]
            duration = prior["first_time_s"][1]
            cert = prior["upper_certificate"]
            row["three_reads"] = triplet(at, holds(duration, Q(cert[4]), cert[1]), duration, waits, power, 4*eps)
            control = old["opposite_blocks"]
            t1, t2 = control["first_read_s"], control["second_read_s"]
            a, b = amplitude(*(power*Q(value) for value in control["wait_probes"][-1][1:]))
            record.need(a > 4*eps and t1 == duration < t2, "same attainable two-reading control")
            row["two_read_control"] = {"read_times_s": [t1, t2],
                                       "critical_rate_K_per_s": [(gap-4*eps)/(2*(t2-t1)) for gap in (a, b)]}
        rows.append(row)
    return marker | {"rows": rows, "summary": summarize(plan, rows)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, old_plan, context, previous, method = bind()
    if args.action == "seal":
        record.need(not OUT.exists() and not FREEZE.exists(), "fresh affine-drift successor")
        record.write(FREEZE, method)
        print(record.sha(FREEZE))
        return
    pin = args.freeze_sha256
    record.need(record.sha(FREEZE) == pin and record.load(FREEZE) == method, "pinned affine-drift method")
    marker = {"version": method["version"], "freeze_sha256": pin}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        record.write(first, marker)
        record.write(result, evaluate(plan, old_plan, context, previous, marker))
        print(record.sha(result))
        return
    record.need(record.load(first) == marker and record.sha(result) == args.study_sha256, "pinned first affine-drift outcome")
    if args.action == "replay":
        record.need(result.read_bytes() == record.encoded(evaluate(plan, old_plan, context, previous, marker)),
                    "byte-identical affine-drift replay")
        print(args.study_sha256)
    else:
        from audit_drift import audit
        checked = audit(plan, old_plan, context, previous, record.load(result), marker)
        sys.stdout.buffer.write(record.encoded(checked | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
