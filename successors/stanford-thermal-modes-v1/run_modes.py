"""Fit two signed thermal modes and test necessary same-sign shape."""

import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import combinations
import json
from math import lcm, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PRODUCER = "storage-density"
RECEIPT = "docs/results/2026/12-03/stanford-thermal-minimax-verification.json"
REPORT = "successors/stanford-thermal-minimax-v1/results/study.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def encode(value):
    return (json.dumps(value, default=str, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()


def claim(path, value):
    with path.open("xb") as file:
        file.write(encode(value))


def bind(producer):
    plan = read(HERE / "protocol.json")
    root = producer.resolve(strict=True)
    receipt, result = root / RECEIPT, root / REPORT
    need(all(p.resolve() == p and p.is_relative_to(root) for p in (receipt, result)), "confined producer artifact paths")
    pin = plan["producer_receipt_sha256"]
    need(digest(receipt) == pin, "pinned EN-02 receipt")
    evidence = read(receipt)
    study_pin = evidence["study_sha256"]
    need(evidence["byte_identical_replay"] and evidence["status"] == evidence["independent_audit"]["status"] == "PASS"
         and evidence["files_sha256"][REPORT] == digest(result) == study_pin, "verified EN-02 artifact bytes")
    archived = read(result)
    need(archived["study"] == plan["producer_study"] and archived["freeze_sha256"] == evidence["freeze_sha256"]
         and archived["times_s"] == plan["times_s"] and archived["counts"]["bounded"] == len(archived["rows"]) == 108,
         "same EN-02 study, units and grid")
    files = ("protocol.json", "README.md", "run_modes.py", "audit_modes.py")
    freeze = {"study": plan["study"], "producer": PRODUCER, "producer_study": archived["study"],
              "producer_freeze_sha256": evidence["freeze_sha256"],
              "producer_files_sha256": {RECEIPT: pin, REPORT: study_pin},
              "files_sha256": {p: digest(HERE / p) for p in files}}
    return plan, archived, freeze


def integer_weights(weights):
    scale = lcm(*(w.denominator for w in weights))
    return tuple(int(w*scale) for w in weights)


def determinant(first, second, i, j, k):
    return ((first[j]-first[i])*(second[k]-second[i])
            -(first[k]-first[i])*(second[j]-second[i]))


def sums(x, n):
    seq = [Q(0)]
    for _ in range(n-1):
        seq.append(1+x*seq[-1])
    return seq


def prepare(plan):
    n = len(plan["times_s"])
    grid = tuple(map(Q, plan["retention_grid"]))
    need(grid == tuple(sorted(set(grid))) and 0 < grid[0] < grid[-1] < 1, "distinct finite passive rates")
    tables = []
    for x, y in combinations(grid, 2):
        first, second = sums(x, n), sums(y, n)
        shapes = []
        for i, j, k, l in combinations(range(n), 4):
            weights = integer_weights((determinant(first, second, j, k, l), -determinant(first, second, i, k, l),
                                       determinant(first, second, i, j, l), -determinant(first, second, i, j, k)))
            shapes.append((i, j, k, l, *weights, sum(map(abs, weights))))
        tables.append((x, y, first, second, shapes))
    differences = []
    for size in range(2, n+1):
        for ids in combinations(range(n), size):
            weights = integer_weights(tuple(Q((-1)**(size-1), prod(i-j for j in ids if j != i)) for i in ids))
            differences.append((ids, weights, sum(map(abs, weights))))
    return tables, differences


def best_at_pair(sample, shapes):
    num, den, active = 0, 1, 0
    for index, (i, j, k, l, a, b, c, d, norm) in enumerate(shapes):
        score = abs(a*sample[i] + b*sample[j] + c*sample[k] + d*sample[l])
        if score*den > num*norm:
            num, den, active = score, norm, index
    return Q(num, den), active


def fit(values, tables, differences):
    unit = lcm(*(v.denominator for v in values))
    sample = [int(v*unit) for v in values]
    chosen, certificates, threshold = 0, [], None
    for index, (_, _, _, _, geometry) in enumerate(tables):
        error, active = best_at_pair(sample, geometry)
        certificates.append(active)
        if threshold is None or error < threshold:
            chosen, threshold = index, error
    error = threshold/unit
    x, y, first, second, geometry = tables[chosen]
    *indices, a, b, c, d, _ = geometry[certificates[chosen]]
    weights = (a, b, c, d)
    dot = sum(w*values[i] for i, w in zip(indices, weights, strict=True))
    direction = 1 if dot >= 0 else -1
    v, w, z = (values[i]-direction*error*(1 if u > 0 else -1)
               for i, u in zip(indices[:3], weights[:3], strict=True))
    i, j, k = indices[:3]
    det = determinant(first, second, i, j, k)
    p = ((w-v)*(second[k]-second[i])-(z-v)*(second[j]-second[i]))/det
    q = ((first[j]-first[i])*(z-v)-(first[k]-first[i])*(w-v))/det
    base = v-p*first[i]-q*second[i]
    need(max(abs(base+p*s+q*t-value) for s, t, value in zip(first, second, values, strict=True)) == error,
         "explicit optimum fits every sample")

    shape = {}
    for name, sign in (("warming", 1), ("cooling", -1)):
        worst = max((Q(sign*sum(w*sample[i] for i, w in zip(ids, weights, strict=True)), unit*norm), ids)
                    for ids, weights, norm in differences)
        shape[name] = {"necessary_error_K": max(Q(0), worst[0]), "witness_indices": worst[1]}

    return {"minimum_grid_error_K": error, "pair_retention": [x, y], "fit": [base, p, q],
            "lower_certificate_indices": certificates, "same_sign_shape": shape}


def summarize(plan, rows):
    budget = Q(plan["sample_error_budget_K"])
    counts = Counter()
    for row in rows.values():
        old_lo, old_hi = map(Q, row["one_state_error_K"])
        fit_pass = Q(row["minimum_grid_error_K"]) <= budget
        excluded = all(Q(d["necessary_error_K"]) > budget for d in row["same_sign_shape"].values())
        counts["two_mode_grid_compatible"] += fit_pass
        counts["two_mode_grid_excluded"] += not fit_pass
        counts["both_same_sign_orientations_excluded"] += excluded
        counts["same_sign_excluded_with_signed_grid_fit"] += excluded and fit_pass
        if excluded and fit_pass:
            need(Q(row["fit"][1])*Q(row["fit"][2]) < 0, "same-sign exclusion requires opposite fitted increments")
        if old_lo > budget:
            counts["one_state_excluded"] += 1
            counts["one_state_excluded_grid_compatible"] += fit_pass
            counts["one_state_excluded_and_same_sign_excluded"] += excluded
        elif old_hi > budget:
            counts["one_state_open"] += 1
    return dict(counts)


def evaluate(plan, archived, marker):
    tables, differences = prepare(plan)
    result = {}
    for name, row in archived["rows"].items():
        need(row["status"] == "bounded" and len(row["grid_surface_C"]) == len(plan["times_s"]), "supported EN-02 trace")
        result[name] = {"identity": row["identity"], "one_state_error_K": row["minimum_error_K"]} | fit(
            list(map(Q, row["grid_surface_C"])), tables, differences)
    return marker | {"times_s": plan["times_s"], "retention_pairs": len(tables), "shape_constraints": len(differences),
                     "rows": result, "summary": summarize(plan, result)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--producer-root", type=Path, default=OWNER.parent / PRODUCER)
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, archived, freeze = bind(args.producer_root)
    if args.action == "seal":
        need(not OUT.exists(), "fresh two-mode study")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == freeze and digest(FREEZE) == args.freeze_sha256, "pinned modal study method")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256,
              "producer_study_sha256": freeze["producer_files_sha256"][REPORT]}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, evaluate(plan, archived, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned modal study outcome")
    if args.action == "replay":
        need(study.read_bytes() == encode(evaluate(plan, archived, marker)), "byte-identical modal study replay")
        print(args.study_sha256)
    else:
        from audit_modes import audit
        sys.stdout.buffer.write(encode(audit(plan, archived, read(study), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
