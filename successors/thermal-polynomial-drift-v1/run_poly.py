"""Verify balanced polynomial-drift cancellation on the archived thermal pairs."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("thermal-affine-drift-v1")
sys.path.insert(0, str(PARENT))
import run_drift as affine
from run_drift import AMBIGUOUS, FINITE, amplitude, holds, interval, observations, record

RECEIPT = OWNER / "docs/results/2026/12-02/thermal-affine-drift-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_poly.py", "audit_poly.py")


def bind():
    plan = record.load(HERE / "protocol.json")
    record.need(record.sha(RECEIPT) == plan["affine_receipt_sha256"], "pinned affine receipt")
    receipt = record.load(RECEIPT)
    record.need(receipt["status"] == receipt["independent_audit"]["status"] == "PASS"
                and all(record.sha(record.child(OWNER, p)) == pin for p,pin in receipt["files_sha256"].items()),
                "verified affine predecessor files")
    _, parent, context, _, old_method = affine.bind()
    freeze, result = PARENT / "freeze.json", PARENT / "results/study.json"
    record.need(record.sha(freeze) == receipt["freeze_sha256"] and record.load(freeze) == old_method
                and record.sha(result) == receipt["study_sha256"], "pinned affine capture and method")
    method = {"version": plan["version"], "affine_receipt_sha256": plan["affine_receipt_sha256"],
              "files_sha256": {p: record.sha(HERE / p) for p in FILES}}
    return plan, parent, context, record.load(result), method


def polarities(reads):
    weights = [Q((-1)**i * comb(reads-1, i), 2**(reads-2)) for i in range(reads)]
    return {signs: tuple(sum(weights[r]*signs[r-lag] for r in range(lag, reads)) for lag in range(reads))
            for signs in ((1, *tail) for tail in product((-1, 1), repeat=reads-1))}


def bound(tails, weights, power):
    low, high = Q(0), Q(0)
    for (a,b), w in zip(tails, weights, strict=True):
        x, y = sorted((w*a, w*b))
        low += x
        high += y
    return power*low, power*high


def probe_sequence(tails_at, duration, waits, bank, power, threshold):
    reads = len(next(iter(bank)))
    alternate = tuple((-1)**i for i in range(reads))
    tried = []
    chosen_waits = {"alternating": None, "optimized_polarity": None}
    for wait in waits:
        step = duration+wait
        tails = [tails_at(i*step) for i in range(reads)]
        bounds = {signs: bound(tails, weights, power) for signs, weights in bank.items()}
        champion = max(bounds, key=lambda signs: (amplitude(*bounds[signs])[0], signs == alternate, signs))
        upper = max(amplitude(*b)[1] for b in bounds.values())
        tried.append([wait, bounds[alternate], champion, bounds[champion], upper])
        for key, signs in (("alternating", alternate), ("optimized_polarity", champion)):
            if chosen_waits[key] is None and amplitude(*bounds[signs])[0] > threshold:
                chosen_waits[key] = wait
        if None not in chosen_waits.values():
            break
    return {"wait_probes": tried, "first_certified_wait_s": chosen_waits,
            "first_certified_end_s": {k: None if w is None else reads*duration+(reads-1)*w
                                      for k,w in chosen_waits.items()}}


def curvature_control(archived, threshold):
    a,b,c = archived["read_times_s"]
    record.need(a < b < c and c-b == b-a, "same equidistant three-read witness")
    gap = amplitude(*map(Q, archived["wait_probes"][-1][1:]))
    critical = [(value-threshold)/(c-b)**2 for value in gap]
    record.need(critical[0] > 0, "positive curvature margin on archived triplet")
    return critical


def summarize(plan, rows):
    by_degree = {}
    for degree in map(str, plan["polynomial_degrees"]):
        entries = [r["polynomial"][degree] for r in rows if "polynomial" in r]
        stats = {}
        for mode in ("alternating", "optimized_polarity"):
            times = [r["first_certified_end_s"][mode] for r in entries if r["first_certified_end_s"][mode] is not None]
            stats[mode] = {"witnesses": len(times), "range_s": [min(times),max(times)] if times else None,
                           "zero_wait": sum(r["first_certified_wait_s"][mode] == 0 for r in entries),
                           "by_deadline_s": {str(t): sum(end <= t for end in times) for t in plan["deadline_s"]}}
        stats["earlier_optimized_witnesses"] = sum(
            (b := r["first_certified_end_s"]["optimized_polarity"]) is not None
            and ((a := r["first_certified_end_s"]["alternating"]) is None or b < a) for r in entries)
        by_degree[degree] = stats
    controls = {}
    for candidate in plan["three_read_curvature_K_per_s2"]:
        q = Q(candidate)
        controls[candidate] = Counter("separated" if q < a else "overlap" if q >= b else "unresolved"
                                      for r in rows if "critical_three_read_curvature_K_per_s2" in r
                                      for a,b in (r["critical_three_read_curvature_K_per_s2"],))
    return {"low_error_all_horizon": Counter(r["low_error_class"] for r in rows),
            "high_error_all_horizon": Counter(r["high_error_class"] for r in rows),
            "by_degree": by_degree, "curvature_controls": controls}


def evaluate(plan, offset_plan, context, predecessor, marker):
    _, parent, inherited, cards, calibrated = context
    power, eps, high = map(Q, (parent["reference_peak_W"], offset_plan["epsilon_K"], offset_plan["high_error_control_K"]))
    scale = Q(parent["scale"])
    waits = [0, *(2**i for i in range(plan["maximum_wait_power_of_two"]+1))]
    banks = {str(d): polarities(d+2) for d in plan["polynomial_degrees"]}
    rows = []
    for (card, ident), peak, terminal, old in zip(cards, inherited["rows"], calibrated["rows"], predecessor["rows"], strict=True):
        index, pin = card["parameter_index"], ident["source_parameters_sha256"]
        record.need(all(p["parameter_index"] == index and p["source_parameters_sha256"] == pin for p in (peak,terminal,old)),
                    "same source pair across frozen roles")
        status, control = [affine.offset.classification(peak["peak_step_gap_K_per_W"], 2*x/power) for x in (eps,high)]
        record.need(status == old["low_error_class"] and control == old["high_error_class"] == AMBIGUOUS,
                    "same all-duration classes")
        row = {"parameter_index": index, "source_parameters_sha256": pin, "low_error_class": status,
               "high_error_class": control}
        if status == FINITE:
            model = tuple(Q(card["parameters"][k]) for k in record.NAMES)
            at = observations(parent, model, (scale*model[0], *model[1:]))
            prior = terminal["budgets"][0]
            duration, cert = prior["first_time_s"][1], prior["upper_certificate"]
            wave = holds(duration, Q(cert[4]), cert[1])
            record.need(sum(d*s for d,s in wave) == 0, "balanced prototype waveform")

            @cache
            def tail(shift):
                return interval(at, wave, shift)

            record.need(power*tail(0)[0] > 2*eps, "strict separation in the zero interaction limit")
            row["polynomial"] = {d: probe_sequence(tail, duration, waits, bank, power, 4*eps) for d,bank in banks.items()}
            row["critical_three_read_curvature_K_per_s2"] = curvature_control(old["three_reads"], 4*eps)
            tail.cache_clear()
        rows.append(row)
    return marker | {"rows": rows, "summary": summarize(plan, rows)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, parent, context, old, method = bind()
    if args.action == "seal":
        record.need(not OUT.exists() and not FREEZE.exists(), "fresh polynomial drift successor")
        record.write(FREEZE, method)
        print(record.sha(FREEZE))
        return
    record.need(record.sha(FREEZE) == args.freeze_sha256 and record.load(FREEZE) == method,
                "pinned polynomial drift method")
    marker = {"version": method["version"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        record.write(first, marker)
        record.write(result, evaluate(plan, parent, context, old, marker))
        print(record.sha(result))
        return
    record.need(record.load(first) == marker and record.sha(result) == args.study_sha256, "pinned first polynomial result")
    if args.action == "replay":
        record.need(result.read_bytes() == record.encoded(evaluate(plan, parent, context, old, marker)),
                    "byte-identical polynomial drift replay")
        print(args.study_sha256)
    else:
        from audit_poly import audit
        checked = audit(plan, parent, context, old, record.load(result), marker)
        sys.stdout.buffer.write(record.encoded(checked | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
