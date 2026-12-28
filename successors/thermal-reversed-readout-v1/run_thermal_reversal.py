"""Screen mirrored heat trials with either shared clock drift or a reset jump."""

import argparse
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import ceil, floor, gcd
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("thermal-common-readout-v1")
RECEIPT = OWNER / "docs/results/2026/12-02/thermal-common-readout-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
FILES = ("protocol.json", "README.md", "run_thermal_reversal.py", "audit_thermal_reversal.py")

sys.path.insert(0, str(PARENT))
import run_common as parent
from run_common import amplitude, interval, observations, poly, record


def bind():
    plan = record.load(HERE / "protocol.json")
    receipt_pin = plan["parent_receipt_sha256"]
    record.need(record.sha(RECEIPT) == receipt_pin, "pinned common readout receipt")
    receipt = record.load(RECEIPT)
    record.need(receipt["status"] == receipt["independent_audit"]["status"] == "PASS"
                and receipt["byte_identical_replay"]
                and all(record.sha(record.child(OWNER, p)) == h for p, h in receipt["files_sha256"].items()),
                "verified original common readout evidence")
    prior, context, _, method = parent.bind()
    outcome = PARENT / "results/study.json"
    record.need(record.sha(parent.FREEZE) == receipt["freeze_sha256"] and record.load(parent.FREEZE) == method
                and record.sha(outcome) == receipt["study_sha256"]
                and record.load(PARENT / "results/first-attempt.json") == {
                    "version": prior["version"], "freeze_sha256": receipt["freeze_sha256"]},
                "same first common readout capture")
    record.need(plan["bias_models"] == ["common_clock", "common_clock_with_step"]
                and plan["reset_gaps_in_run_lengths"] == [0, 1], "registered drift models and reset spacings")
    freeze = {"version": plan["version"], "parent_receipt_sha256": receipt_pin,
              "files_sha256": {p: record.sha(HERE / p) for p in FILES}}
    return plan, prior, context, record.load(outcome), freeze


def determinant(rows):
    a = [list(row) for row in rows]
    sign, previous = 1, 1
    for i in range(len(a)-1):
        j = next((j for j in range(i, len(a)) if a[j][i]), None)
        if j is None:
            return 0
        if j != i:
            a[i], a[j] = a[j], a[i]
            sign = -sign
        divisor = a[i][i]
        for r in range(i+1, len(a)):
            for c in range(i+1, len(a)):
                a[r][c] = (divisor*a[r][c]-a[r][i]*a[i][c])//previous
        previous = divisor
    return sign*a[-1][-1]


@cache
def circuits(design):
    """Cofactors of full-rank extra-row sets give all minimal contrasts."""
    rank = len(design[0])
    found = set()
    for rows in combinations(range(len(design)), rank+1):
        weights = [(-1)**i * determinant([design[j] for j in rows if j != omit]) for i, omit in enumerate(rows)]
        divisor = gcd(*weights)
        if divisor:
            sign = 1 if next(w for w in weights if w) > 0 else -1
            found.add(tuple((j, sign*w//divisor) for j, w in zip(rows, weights, strict=True) if w))
    record.need(found, "nonempty finite bank of drift-annihilating contrasts")
    return tuple(sorted(found))


def joined_bank(schedules, degree, plan):
    designs = {}
    for i, entry in enumerate(schedules):
        block, wait, end = (entry[key] for key in ("block_s", "wait_s", "end_s"))
        actual = tuple(block+j*(block+wait) for j in range(degree+2))
        record.need(actual[-1] == end and all(t % block == 0 for t in actual), "frozen evenly spaced read clocks")
        for pause in plan["reset_gaps_in_run_lengths"]:
            clock = actual + tuple((1+pause)*end+t for t in actual)
            for mode in plan["bias_models"]:
                design = [tuple((t//block)**k for k in range(degree+1)) for t in clock]
                if mode == "common_clock_with_step":
                    design = [a + (int(j >= len(actual)),) for j, a in enumerate(design)]
                designs[i, pause, mode] = circuits(tuple(design))
    return designs


def radius(gaps, bank):
    """Enclose the critical error in outward-rounded integer ticks."""
    low, high = 0, 0
    for weights in bank:
        norm = 2*sum(abs(w) for _, w in weights)
        lo = hi = 0
        for i, w in weights:
            a, b = gaps[i]
            lo += w*(a if w > 0 else b)
            hi += w*(b if w > 0 else a)
        low = max(low, max(0, lo, -hi)//norm)
        high = max(high, -(-max(-lo, hi)//norm))
    return low, high


def scores(plan, schedules, matrix, eps):
    values = {}
    for pause in plan["reset_gaps_in_run_lengths"]:
        values[str(pause)] = {}
        for mode, columns in matrix.items():
            options = []
            for i, bounds in enumerate(zip(*(row[str(pause)] for row in columns), strict=True)):
                a, b = zip(*bounds, strict=True)
                options.append({
                    "index": i, "elapsed_s": (2+pause)*schedules[i]["end_s"],
                    "coverage": [sum(x > eps for x in a), sum(x > eps for x in b)],
                    "critical_halfwidth_ticks": [min(a), min(b)],
                })
            best = {}
            for metric in ("coverage", "critical_halfwidth_ticks"):
                pick = min(options, key=lambda x: (-x[metric][0], x["elapsed_s"], x["index"]))
                best[metric] = pick | {"optimal_interval": [pick[metric][0], max(x[metric][1] for x in options)]}
            values[str(pause)][mode] = {"all_schedules": options, "best": best}
    return values


def evaluate(plan, prior, context, old, marker):
    _, thermal, _, cards, _ = context
    scale, power, eps = map(Q, (thermal["scale"], prior["reference_peak_W"], prior["epsilon_K"]))
    units = plan["ticks_per_K"]
    groups = old["degrees"]
    need_bank = {int(d): joined_bank(data["schedules"], int(d), plan) for d, data in groups.items()}
    signs = {int(d): tuple((-1)**j for j in range(int(d)+2)) for d in groups}
    independent_weight = {d: poly.polarities(d+2)[signs[d]] for d in signs}
    matrix = {d: {mode: [] for mode in plan["bias_models"]} for d in groups}
    excluded = {tuple(pair) for pair in old["excluded_at_nominal_error"]}
    ready = {d: iter(data["rows"]) for d, data in groups.items()}
    rows = []
    for card, identity in cards:
        pair = [card["parameter_index"], identity["source_parameters_sha256"]]
        if tuple(pair) in excluded:
            continue
        model = tuple(Q(card["parameters"][k]) for k in record.NAMES)
        at = observations(thermal, model, (scale*model[0], *model[1:]))

        @cache
        def tail(duration, lag):
            wave = ((duration//2, 1), (duration//2, -1))
            return interval(at, wave, lag)

        rows.append(pair)
        for degree, data in groups.items():
            d = int(degree)
            ref, reference = next(ready[degree])
            record.need(ref == pair, "same order and finite source pairs")
            bounds = {mode: {str(pause): [] for pause in plan["reset_gaps_in_run_lengths"]} for mode in plan["bias_models"]}
            bank = need_bank[d]
            for i, schedule in enumerate(data["schedules"]):
                length, wait = schedule["block_s"], schedule["wait_s"]
                tails = [tail(length, j*(length+wait)) for j in range(d+2)]
                positive = [poly.bound(tails[:j+1], signs[d][j::-1], power) for j in range(d+2)]
                joined = [(floor(a*units), ceil(b*units)) for a, b in positive]
                joined += [(-b, -a) for a, b in joined]
                baseline = tuple(x/4 for x in amplitude(*poly.bound(tails, independent_weight[d], power)))
                record.need(tuple(map(Q, reference[i])) == baseline,
                            "independent drift parity for the reversed schedule")
                for pause in plan["reset_gaps_in_run_lengths"]:
                    for mode in plan["bias_models"]:
                        bounds[mode][str(pause)].append(radius(joined, bank[i, pause, mode]))
            for mode, group in bounds.items():
                matrix[degree][mode].append(group)
        tail.cache_clear()
        at.cache_clear()
    record.need(len(rows) == plan["expected_nominal_pairs"] and len(rows)+len(excluded) == len(cards) == prior["source_cards"],
                "complete nominal finite and excluded cohort")
    record.need(all(next(x, None) is None for x in ready.values()), "all inherited finite pairs scored")
    return marker | {
        "pair_ids": rows, "excluded_at_nominal_error": old["excluded_at_nominal_error"],
        "high_error_obstructions": old["high_error_obstructions"],
        "degrees": {
            degree: {"schedules": data["schedules"], "pair_radii_ticks": matrix[degree],
                     "summary": scores(plan, data["schedules"], matrix[degree], eps*units)}
            for degree, data in groups.items()
        },
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind()
    if args.action == "seal":
        record.need(not OUT.exists(), "fresh reversed trial study")
        record.write(FREEZE, method)
        print(record.sha(FREEZE))
        return
    record.need(record.sha(FREEZE) == args.freeze_sha256 and record.load(FREEZE) == method, "pinned reversed trial method")
    marker = {"version": method["version"], "freeze_sha256": args.freeze_sha256}
    first, result = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        record.write(first, marker)
        record.write(result, evaluate(*inputs, marker))
        print(record.sha(result))
        return
    record.need(record.load(first) == marker and record.sha(result) == args.study_sha256, "pinned first reversed trial outcome")
    if args.action == "replay":
        record.need(result.read_bytes() == record.encoded(evaluate(*inputs, marker)), "byte-identical reversed trial replay")
        print(args.study_sha256)
    else:
        from audit_thermal_reversal import audit
        proof = audit(*inputs, record.load(result), marker)
        sys.stdout.buffer.write(record.encoded(proof | marker | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
