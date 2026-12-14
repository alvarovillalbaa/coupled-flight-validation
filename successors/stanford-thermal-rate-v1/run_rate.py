"""Fit exact bounded continuation of early temperature slopes on other cells."""

import argparse
from fractions import Fraction as Q
from math import ceil, floor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("stanford-thermal-prefix-error-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/stanford-thermal-prefix-error-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_prefix_error as parent
from run_prefix_error import claim, digest, dot, encode, need, read


def bind(producer):
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["prefix_receipt_sha256"]
    need(pin == digest(RECEIPT) and receipt["byte_identical_replay"] and receipt["gitless"]
         and receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified prefix sensitivity source")
    source = receipt["files_sha256"] | {str(RECEIPT.relative_to(ROOT)): pin}
    owners = {OWNER.name: OWNER, "storage-density": producer.resolve(strict=True)}
    for path, want in source.items():
        repo, *rest = Path(path).parts
        root = owners[repo]
        src = root.joinpath(*rest)
        need(src.resolve() == src and src.is_relative_to(root) and digest(src) == want, "confined pinned sources")
    parent_plan, grid, forecast_source, transfer, method = parent.bind(producer)
    previous = PARENT / "results/study.json"
    need(read(parent.FREEZE) == method and digest(parent.FREEZE) == receipt["freeze_sha256"]
         and digest(previous) == receipt["study_sha256"], "same accepted forecast intervals")
    files = ("README.md", "protocol.json", "run_rate.py", "audit_rate.py")
    freeze = {"study": plan["study"], "source_sha256": source,
              "files_sha256": {name: digest(HERE / name) for name in files}}
    return plan, parent_plan, grid, forecast_source, transfer, read(previous), freeze


def best_factor(samples, penalty, cap):
    terms = sorted((delta / slope, abs(slope)) for slope, delta in samples if slope)
    mass = (sum(w for _, w in terms) - penalty) / 2
    if mass <= 0:
        return Q(0)
    for k, w in terms:
        mass -= w
        if mass <= 0:
            return min(cap, max(Q(0), k))
    raise ValueError("lower fitted rate quantile not found")


def loss_envelope(pred, amplify, radius):
    return pred - amplify * radius, pred + amplify * radius


def mean_bounds(values, scale):
    ticks = [v * scale for v in values]
    return [Q(sum(rounding(v) for v in ticks), len(ticks) * scale) for rounding in (floor, ceil)]


def score(plan, parent_plan, rows, prefix, times):
    groups = {"all": list(rows)}
    for name, row in rows.items():
        model, _, temp, rate = row["identity"]
        groups.setdefault(f"{model}/{temp}C/{rate}C_rate", []).append(name)
    scorecards = {}
    scale = plan["published_mean_resolution_units_per_K"]
    threshold = Q(parent_plan["underprediction_threshold_K"])
    for group, names in groups.items():
        scorecards[group] = {}
        for arm in parent_plan["arms"]:
            by_radius = scorecards[group][arm] = {}
            for key in plan["stress_radii_K"]:
                radius = Q(key)
                by_model = by_radius[key] = {}
                for j, t in enumerate(times):
                    by_label = {}
                    for name in names:
                        y = rows[name]["observed_C"][j]
                        recorded = prefix["rows"][name]["arms"][arm][key]
                        modal = {m: tuple(map(Q, recorded[m][j])) for m in plan["preserved_modal_forecasts"]}
                        learned = {m: loss_envelope(r["nominal_C"][j], r["issue_gain"][j], radius)
                                   for m, r in rows[name]["arms"][arm]["variants"].items()}
                        for label, (a, b) in (modal | learned).items():
                            by_label.setdefault(label, []).append((a, b, y))
                    for label, items in by_label.items():
                        worst = [max(abs(a - y), abs(b - y)) for a, b, y in items]
                        by_model.setdefault(label, []).append({"time_s": t,
                            "worst_mean_absolute_error_K_bounds": mean_bounds(worst, scale),
                            "worst_maximum_absolute_error_K": max(worst),
                            "possible_underprediction_count": sum(y - a > threshold for a, _, y in items)})
    return scorecards


def case(prefix, slope, amp, factors):
    return {"factors": factors, "nominal_C": [prefix + k * slope for k in factors],
            "issue_gain": [1 + amp * k for k in factors]}


def build(plan, parent_plan, grid, forecast, transfer, prefix, marker):
    times = prefix["times_s"]
    need(transfer["issue_times_s"] == [0, 30, 60, 90] and times == transfer["target_times_s"]
         and plan["stress_radii_K"] == parent_plan["radius_K"], "same measurements, horizons and radii")
    need(grid["rows"].keys() == prefix["rows"].keys() == forecast["rows"].keys(), "complete source identity roster")
    signals, ids = {}, {}
    for name, row in prefix["rows"].items():
        early = list(map(Q, forecast["rows"][name]["issue_surface_C"]))
        late = list(map(Q, row["observed_C"]))
        need(early + late == list(map(Q, grid["rows"][name]["grid_surface_C"]))
             and row["identity"] == grid["rows"][name]["identity"], "identical EN-02 issue and target values")
        signals[name] = early, late
        ids[name] = row["identity"]
    caps = [Q(t - 90, 30) for t in times]
    basis = {key: tuple(map(Q, row)) for key, row in plan["temperature_slope_bases"].items()}
    gains = {key: 2 * sum(-c for c in weights if c < 0) for key, weights in basis.items()}
    need(all(len(v) == 4 and sum(v) == 0 and v[-1] >= 0 for v in basis.values()), "translation-invariant slopes")
    slopes = {name: {key: dot(v, early) for key, v in basis.items()} for name, (early, _) in signals.items()}
    rows = {}
    for name, (model, cell, temp, rate) in ids.items():
        early, late = signals[name]
        arm_rows = {}
        for arm in parent_plan["arms"]:
            same_load = arm == "matched"
            donors = sorted(k for k, (m, c, t, r) in ids.items() if m == model and c != cell
                            and ((t, r) == (temp, rate)) == same_load)
            need(len(donors) == (5 if same_load else 25), "complete donor identities")
            variants = {"persistence": case(early[-1], 0, 0, [Q(0)] * len(times))}
            for key, amp in gains.items():
                slope = slopes[name][key]
                variants[key + "/full"] = case(early[-1], slope, amp, caps)
                for training_radius in plan["training_radii_K"]:
                    penalty = len(donors) * Q(training_radius) * amp
                    factors = [best_factor([(slopes[d][key], signals[d][1][j] - signals[d][0][-1]) for d in donors],
                                           penalty, cap) for j, cap in enumerate(caps)]
                    variants[key + "/fit_" + training_radius] = case(early[-1], slope, amp, factors)
            arm_rows[arm] = {"donors": donors, "variants": variants}
        rows[name] = {"identity": ids[name], "observed_C": late, "arms": arm_rows}
    return marker | {"times_s": times, "rows": rows, "summary": score(plan, parent_plan, rows, prefix, times)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--producer-root", type=Path, required=True)
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind(args.producer_root)
    if args.action == "seal":
        need(not OUT.exists(), "fresh temperature rate study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned thermal rate method")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, build(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned thermal rate result")
    if args.action == "replay":
        need(encode(build(*inputs, marker)) == study.read_bytes(), "byte-identical thermal rate replay")
        print(args.study_sha256)
    else:
        from audit_rate import audit
        proof = audit(*inputs, read(study), marker)
        sys.stdout.buffer.write(encode(proof | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
