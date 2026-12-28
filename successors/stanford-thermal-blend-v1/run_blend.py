"""Fit horizon-wise thermal blends with nested specimen holdouts."""

import argparse
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("stanford-thermal-forecast-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/stanford-thermal-forecast-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
MODES = ("one_mode", "two_modes")
BASELINES = (*MODES, "half_weight")

sys.path.insert(0, str(PARENT))
import run_forecast as prior
from run_forecast import candidate, claim, digest, encode, forecast, need, read, total_error


def bind(producer):
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["forecast_receipt_sha256"]
    need(pin == digest(RECEIPT) and receipt["byte_identical_replay"]
         and receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified forecasting parent")
    paths = receipt["files_sha256"] | {str(RECEIPT.relative_to(ROOT)): pin}
    owners = {OWNER.name: OWNER, prior.prior.PRODUCER: producer.resolve(strict=True)}
    for path, expected in paths.items():
        repo, *rest = Path(path).parts
        root = owners[repo]
        src = root.joinpath(*rest)
        need(src.resolve() == src and src.is_relative_to(root) and digest(src) == expected, "confined verified input")
    parent_plan, earlier, grid, parent_method = prior.bind(producer)
    archived = PARENT / "results/study.json"
    need(digest(archived) == receipt["study_sha256"] and digest(prior.FREEZE) == receipt["freeze_sha256"]
         and read(prior.FREEZE) == parent_method, "same frozen outer predictions")
    outer = read(archived)
    for key in ("issue_times_s", "target_times_s"):
        need(outer[key] == parent_plan[key], "same issue and scoring times")
    files = ("protocol.json", "README.md", "run_blend.py", "audit_blend.py")
    freeze = {"study": plan["study"], "source_sha256": paths,
              "files_sha256": {name: digest(HERE / name) for name in files}}
    return earlier, grid, outer, freeze


def weight(points):
    terms = sorted(((y - a) / (b - a), abs(b - a)) for a, b, y in points if a != b)
    if not terms:
        return Q(0)
    remainder = sum(slope for _, slope in terms) / 2
    for crossing, slope in terms:
        remainder -= slope
        if remainder <= 0:
            return min(Q(1), max(Q(0), crossing))
    raise ValueError("weighted median missing")


def prepare(signals, families):
    predictions = {}
    errors = {}
    for label, cards in families.items():
        predictions[label] = {name: [forecast(item, values[:4])[0] for item in cards] for name, values in signals.items()}
        errors[label] = {name: [total_error(pred, signals[name][4:]) for pred in points]
                         for name, points in predictions[label].items()}
    return predictions, errors


def choose(errors, donors):
    return min((sum(losses), i) for i, losses in enumerate(zip(*(errors[n] for n in donors), strict=True)))[1]


def inner_forecast(held, donors, families, predictions, errors):
    group = [d for d in donors if d != held]
    choice = {}
    for label, items in families.items():
        i = choose(errors[label], group)
        choice[label] = {"retentions": items[i][0], "predicted_C": predictions[label][held][i]}
    return {"fit_cells": group, "forecasts": choice}


def fit_blend(donors, signals, families, predictions, errors):
    inner = {name: inner_forecast(name, donors, families, predictions, errors) for name in donors}
    weights = []
    for j in range(len(signals[donors[0]]) - 4):
        triples = [(r["forecasts"]["one_mode"]["predicted_C"][j], r["forecasts"]["two_modes"]["predicted_C"][j],
                    signals[name][4+j]) for name, r in inner.items()]
        weights.append(weight(triples))
    return inner, weights


def summarize(rows, outer):
    def metrics(roles):
        errors = defaultdict(list)
        for name in roles:
            row = outer["rows"][name]
            actual = list(map(Q, row["observed_target_C"]))
            by_mode = {label: row["forecasts"][label]["predicted_C"] for label in MODES}
            by_mode |= {label: rows[name][f"{label}_predicted_C"] for label in ("half_weight", "fitted_blend")}
            for label, values in by_mode.items():
                errors[label].append([abs(Q(v)-y) for v, y in zip(values, actual, strict=True)])
        mae = {label: [sum(col)/len(roles) for col in zip(*series, strict=True)] for label, series in errors.items()}
        maximum = {label: max(v[-1] for v in series) for label, series in errors.items()}
        counts = {}
        for label in BASELINES:
            changes = [a[-1]-b[-1] for a, b in zip(errors["fitted_blend"], errors[label], strict=True)]
            counts[label] = {"better": sum(c < 0 for c in changes), "equal": changes.count(0),
                             "worse": sum(c > 0 for c in changes)}
        return {"traces": len(roles), "mae_K": mae, "maximum_at_240s_K": maximum, "comparisons_at_240s": counts}

    groups = defaultdict(list)
    for name in rows:
        model, _, temp, rate = outer["rows"][name]["identity"]
        groups[model, temp, rate].append(name)
    group_metrics = {f"{m}/{t}C/{r}C_rate": metrics(names) for (m, t, r), names in sorted(groups.items())}
    return {"pooled": metrics(list(rows)), "groups": group_metrics,
            "previous_one_state_exclusions": metrics([n for n in rows if outer["rows"][n]["one_state_incompatible"]]),
            "groups_improved_at_240s": {label: sum(g["mae_K"]["fitted_blend"][-1] < g["mae_K"][label][-1]
                                                  for g in group_metrics.values()) for label in BASELINES}}


def evaluate(earlier, grid, outer, marker):
    n = len(earlier["times_s"])
    rates = tuple(map(Q, earlier["retention_grid"]))
    families = {"one_mode": [candidate(n, x) for x in (*rates, Q(1))],
                "two_modes": [candidate(n, x, y) for x, y in combinations(rates, 2)]}
    groups = defaultdict(dict)
    for name, row in grid["rows"].items():
        model, cell, temp, rate = row["identity"]
        need(row["status"] == "bounded" and len(row["grid_surface_C"]) == n and
             row["identity"] == outer["rows"][name]["identity"], "same bounded specimen trajectory")
        groups[model, temp, rate][cell] = name
    rows = {}
    for peers in groups.values():
        need(len(peers) == 6, "six different specimens per group")
        names = [name for _, name in sorted(peers.items())]
        signals = {x: list(map(Q, grid["rows"][x]["grid_surface_C"])) for x in names}
        predictions, errors = prepare(signals, families)
        for name in names:
            row = outer["rows"][name]
            donors = [x for x in names if x != name]
            need(row["donors"] == donors, "same outer held-out role")
            inner, fitted = fit_blend(donors, signals, families, predictions, errors)
            a, b = [list(map(Q, row["forecasts"][label]["predicted_C"])) for label in MODES]
            rows[name] = {"inner": inner, "two_mode_weights": fitted,
                          "fitted_blend_predicted_C": [x+w*(y-x) for x, y, w in zip(a, b, fitted, strict=True)],
                          "half_weight_predicted_C": [(x+y)/2 for x, y in zip(a, b, strict=True)]}
    need(len(rows) == 108 and rows.keys() == outer["rows"].keys(), "complete outer forecasts")
    return marker | {"issue_times_s": outer["issue_times_s"], "target_times_s": outer["target_times_s"],
                     "rows": rows, "summary": summarize(rows, outer)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--producer-root", type=Path, default=ROOT / prior.prior.PRODUCER)
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind(args.producer_root)
    if args.action == "seal":
        need(not OUT.exists(), "fresh nested forecast study")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned thermal blend freeze")
    marker = {"study": method["study"], "freeze_sha256": args.freeze_sha256, "producer_grid_sha256": inputs[-1]["producer_grid_sha256"]}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, evaluate(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned thermal blend result")
    if args.action == "replay":
        need(study.read_bytes() == encode(evaluate(*inputs, marker)), "byte-identical thermal blend replay")
        print(args.study_sha256)
    else:
        from audit_blend import audit
        sys.stdout.buffer.write(encode(audit(*inputs, read(study), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
