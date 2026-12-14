"""Certify core-capacity readout despite a constant unknown sensor offset."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("balanced-heat-timing-v1")
sys.path.insert(0, str(PARENT))
import run_timing as timing
from run_timing import AMBIGUOUS, FINITE, observations, record, searcher
from window import bracket, certify

RECEIPT = OWNER / "docs/results/2026/11-28/balanced-heat-timing-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("README.md", "protocol.json", "run_offset.py", "audit_offset.py")
OPEN = "OPEN_PEAK_INTERVAL"


def bind():
    plan = record.load(HERE / "protocol.json")
    record.need(record.sha(RECEIPT) == plan["timing_receipt_sha256"], "pinned calibrated-timing receipt")
    receipt = record.load(RECEIPT)
    record.need(receipt["status"] == "PASS" and
                all(record.sha(record.child(OWNER, p)) == pin for p, pin in receipt["files_sha256"].items()),
                "unchanged calibrated-timing evidence")
    timing_plan, parent, _, unrestricted, _, cards, method = timing.bind()
    prefix = f"successors/{PARENT.name}/"
    calibrated = timing.recorded(timing.claim(method, receipt["freeze_sha256"]),
                                 receipt["files_sha256"][prefix + "results/study.json"])
    record.need(len(cards) == plan["source_cards"] and parent["reference_peak_W"] == plan["reference_peak_W"]
                and parent["error_budgets_K"] == [plan["epsilon_K"], plan["high_error_control_K"]], "same cards and error budgets")
    freeze = {"version": plan["version"], "timing_receipt_sha256": plan["timing_receipt_sha256"],
              "files_sha256": {p: record.sha(HERE / p) for p in FILES}}
    return plan, (timing_plan, parent, unrestricted, cards, calibrated), freeze


def classification(peak, target):
    a, b = map(Q, peak)
    return AMBIGUOUS if 2 * b <= target else FINITE if 2 * a > target else OPEN


def holds(time, cut, sign):
    half = Q(time, 2)
    return [(d, s) for d, s in ((half - cut, -sign), (half, sign), (cut, -sign)) if d]


def interval(at, wave, shift=0):
    ending = sum(d for d, _ in wave) + shift
    lower = upper = Q(0)
    for d, sign in wave:
        start, stop = at(ending - d)[0], at(ending)[0]
        if sign == 1:
            lower += stop[0] - start[1]
            upper += stop[1] - start[0]
        else:
            lower += start[0] - stop[1]
            upper += start[1] - stop[0]
        ending -= d
    return lower, upper


def initial_reference(plan, window_plan, at, model, changed, source, prior, threshold):
    old_failure = prior["first_time_s"][0]
    peak_upper = Q(source["peak_step_gap_K_per_W"][1])
    near_mode = max(map(Q, source["mode_bracket_s"]), key=lambda x: at(x)[0][0])
    upper = None
    for k in range(plan["maximum_initial_reference_horizon_power_of_two"] + 1):
        trial = 1 << k
        if trial <= old_failure or trial < 2 * near_mode:
            continue
        bound = interval(at, holds(trial, near_mode, -1))
        if bound[0] > threshold:
            upper = (trial, ["feasible_only", -1, near_mode, near_mode, near_mode, *bound])
            break
    if upper is None:
        return {"status": FINITE, "first_time_s": None, "registered_upper_search_exhausted": True}
    grid = 1 << window_plan["window_grid_bits"]
    propose = searcher(model, changed, grid)
    time, low, high, unknown = bracket(threshold, old_failure, upper[0], propose,
                                       lambda t: certify(t, at, model, peak_upper, threshold, propose(t)[0], window_plan))
    if high is None:
        record.need(time[1] == upper[0], "same certified upper fallback time")
        high = upper[1]
    return {"status": FINITE, "first_time_s": time, "lower_certificate": low, "upper_certificate": high,
            "unresolved_test_s": unknown, "upper_search_time_s": upper[0]}


def opposite_blocks(plan, at, prior, threshold):
    first_end = prior["first_time_s"][1]
    cert = prior["upper_certificate"]
    wave = holds(first_end, Q(cert[4]), cert[1])
    first = interval(at, wave)
    record.need(first[0] > threshold / 2 and sum(d*s for d, s in wave) == 0,
                "strong first pulse with zero net heat")
    probes = []
    for wait in (0, *(1 << k for k in range(plan["maximum_wait_power_of_two"] + 1))):
        tail = interval(at, wave, first_end + wait)
        contrast = 2 * first[0] - tail[1], 2 * first[1] - tail[0]
        probes.append([wait, *contrast])
        if max(contrast[0], -contrast[1]) > threshold:
            return {"status": FINITE, "first_read_s": first_end, "second_read_s": 2 * first_end + wait,
                    "wait_probes": probes}
    return {"status": FINITE, "first_read_s": first_end, "second_read_s": None, "wait_probes": probes}


def summary(plan, rows):
    counts = {mode: Counter(row[mode]["status"] for row in rows) for mode in ("initial_reference", "opposite_blocks")}
    brackets = [r["initial_reference"]["first_time_s"] for r in rows if r["initial_reference"].get("first_time_s")]
    second_reads = [r["opposite_blocks"]["second_read_s"] for r in rows if r["opposite_blocks"].get("second_read_s")]
    return {"all_horizon_counts": counts, "high_error_all_horizon_ambiguous": len(rows),
            "initial_reference_certified_brackets": len(brackets),
            "initial_reference_one_second_brackets": sum(b-a == 1 for a, b in brackets),
            "initial_reference_earliest_s": [min(a for a, _ in brackets), min(b for _, b in brackets)] if brackets else None,
            "initial_reference_latest_s": [max(a for a, _ in brackets), max(b for _, b in brackets)] if brackets else None,
            "opposite_blocks_witnesses": len(second_reads),
            "opposite_blocks_without_wait": sum(r["opposite_blocks"].get("second_read_s") is not None
                                               and r["opposite_blocks"]["wait_probes"][-1][0] == 0 for r in rows),
            "opposite_blocks_latest_witness_s": max(second_reads, default=None),
            "certified_by_deadline_s": {str(t): {"initial_reference": sum(b <= t for _, b in brackets),
                                                "opposite_blocks": sum(b <= t for b in second_reads)}
                                        for t in plan["report_deadlines_s"]}}


def evaluate(plan, context, marker):
    window_plan, parent, old, cards, calibrated = context
    power, eps, high = map(Q, (parent["reference_peak_W"], plan["epsilon_K"], plan["high_error_control_K"]))
    scale = Q(parent["scale"])
    target = 4 * eps / power
    rows = []
    for (card, identity), source, certified in zip(cards, old["rows"], calibrated["rows"], strict=True):
        index = card["parameter_index"]
        pin = identity["source_parameters_sha256"]
        record.need(index == source["parameter_index"] == certified["parameter_index"] and
                    pin == source["source_parameters_sha256"] == certified["source_parameters_sha256"], "identical thermal pair")
        prior = certified["budgets"][0]
        peak = source["peak_step_gap_K_per_W"]
        single = classification(peak, target)
        pair = classification(peak, target / 2)
        record.need(pair == prior["all_horizon_status"] and classification(peak, 2 * high / power) == AMBIGUOUS,
                    "same calibrated classes and high-error control")
        a, b = {"status": single}, {"status": pair}
        if pair == FINITE:
            model = tuple(Q(card["parameters"][k]) for k in record.NAMES)
            changed = (scale * model[0], *model[1:])
            at = observations(parent, model, changed)
            if single == FINITE:
                a = initial_reference(plan, window_plan, at, model, changed, source, prior, target)
            b = opposite_blocks(plan, at, prior, target)
        rows.append({"parameter_index": index, "source_parameters_sha256": pin, "initial_reference": a, "opposite_blocks": b})
    return marker | {"rows": rows, "summary": summary(plan, rows)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, context, method = bind()
    if args.action == "seal":
        record.need(not OUT.exists() and not FREEZE.exists(), "fresh offset experiment")
        record.write(FREEZE, method)
        print(record.sha(FREEZE))
        return
    pin = args.freeze_sha256
    record.need(record.sha(FREEZE) == pin and record.load(FREEZE) == method, "pinned offset-cancellation method")
    marker = {"version": method["version"], "freeze_sha256": pin}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        record.write(first, marker)
        record.write(result, evaluate(plan, context, marker))
        print(record.sha(result))
        return
    record.need(record.load(first) == marker and record.sha(result) == args.study_sha256, "pinned first offset outcome")
    if args.action == "replay":
        record.need(result.read_bytes() == record.encoded(evaluate(plan, context, marker)), "byte-identical offset replay")
        print(args.study_sha256)
    else:
        from audit_offset import audit
        compiled = audit(plan, context, record.load(result), marker)
        sys.stdout.buffer.write(record.encoded(compiled | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
