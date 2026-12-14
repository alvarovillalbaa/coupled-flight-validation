"""Select thermal retentions on other cells and forecast a held-out prefix."""

import argparse
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PARENT = HERE.with_name("stanford-thermal-modes-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/stanford-thermal-modes-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_modes as prior
from run_modes import claim, determinant, digest, encode, need, read, sums


def bind(producer):
    plan = read(HERE / "protocol.json")
    receipt_pin = plan["modal_receipt_sha256"]
    need(digest(RECEIPT) == receipt_pin, "pinned modal verification")
    proof = read(RECEIPT)
    roots = {OWNER.name: OWNER, prior.PRODUCER: producer.resolve(strict=True)}
    for path, h in proof["files_sha256"].items():
        repo, *rest = Path(path).parts
        root = roots[repo]
        source = root.joinpath(*rest)
        need(source.resolve() == source and source.is_relative_to(root) and digest(source) == h,
             "confined verified transcript and model")
    earlier, producer_grid, parent_freeze = prior.bind(producer)
    need(read(PARENT / "freeze.json") == parent_freeze and digest(PARENT / "freeze.json") == proof["freeze_sha256"]
         and proof["byte_identical_replay"] and proof["status"] == proof["independent_audit"]["status"] == "PASS",
         "verified modal producer and consumer lineage")
    archive = PARENT / "results/study.json"
    need(digest(archive) == proof["study_sha256"] and producer_grid["counts"]["bounded"] == 108,
         "verified all original trajectories")
    need(earlier["times_s"] == plan["issue_times_s"] + plan["target_times_s"]
         and len(plan["issue_times_s"]) == 4, "same ordered measured times")
    files = ("protocol.json", "README.md", "run_forecast.py", "audit_forecast.py")
    freeze = {"study": plan["study"], "modal_receipt_sha256": receipt_pin,
              "modal_study_sha256": proof["study_sha256"],
              "producer_grid_sha256": parent_freeze["producer_files_sha256"][prior.REPORT],
              "files_sha256": {name: digest(HERE / name) for name in files}}
    return plan, earlier, producer_grid, freeze


def candidate(n, x, y=None):
    first = sums(x, n)
    if y is None:
        circuits = [((i, j, k), (first[k]-first[j], first[i]-first[k], first[j]-first[i]))
                    for i, j, k in combinations(range(4), 3)]
        return (x,), first, None, circuits
    second = sums(y, n)
    weights = (determinant(first, second, 1, 2, 3), -determinant(first, second, 0, 2, 3),
               determinant(first, second, 0, 1, 3), -determinant(first, second, 0, 1, 2))
    return (x, y), first, second, [((0, 1, 2, 3), weights)]


def forecast(item, early):
    _, first, second, circuits = item
    best = None
    for indices, weights in circuits:
        residual = sum(early[i]*w for i, w in zip(indices, weights, strict=True))
        loss = abs(residual)/sum(map(abs, weights))
        if best is None or loss > best[0]:
            best = loss, residual, indices, weights
    loss, residual, indices, weights = best
    direction = 1 if residual >= 0 else -1
    coefficients = 2 if second is None else 3
    active = [early[i]-direction*loss*(1 if u > 0 else -1)
              for i, u in zip(indices[:coefficients], weights[:coefficients], strict=True)]
    i, j, *_ = indices
    if second is None:
        p = (active[1]-active[0])/(first[j]-first[i])
        initial = active[0]-p*first[i]
        fitted = [initial+p*x for x in first]
    else:
        k = indices[2]
        u, v = active[1]-active[0], active[2]-active[0]
        det = determinant(first, second, i, j, k)
        p = (u*(second[k]-second[i])-v*(second[j]-second[i]))/det
        q = ((first[j]-first[i])*v-(first[k]-first[i])*u)/det
        initial = active[0]-p*first[i]-q*second[i]
        fitted = [initial+p*x+q*y for x, y in zip(first, second, strict=True)]
    need(max(abs(x-y) for x, y in zip(fitted[:4], early, strict=True)) == loss, "attaining early-reading fit")
    return fitted[4:], loss


def total_error(pred, observed):
    return sum(abs(x-y) for x, y in zip(pred, observed, strict=True))


def evaluate(plan, earlier, upstream, marker):
    n = len(earlier["times_s"])
    grid = list(map(Q, earlier["retention_grid"]))
    families = {"one_mode": [candidate(n, x) for x in (*grid, Q(1))],
                "two_modes": [candidate(n, x, y) for x, y in combinations(grid, 2)]}
    groups = defaultdict(dict)
    for name, row in upstream["rows"].items():
        model, cell, temp, rate = row["identity"]
        need(row["status"] == "bounded" and len(row["grid_surface_C"]) == n, "complete registered trace")
        groups[model, temp, rate][cell] = name

    rows = {}
    for _, peers in sorted(groups.items()):
        need(len(peers) == 6, "six different donor and target cells")
        names = [name for _, name in sorted(peers.items())]
        signals = {name: list(map(Q, upstream["rows"][name]["grid_surface_C"])) for name in names}
        scores, predictions = {}, {}
        for label, items in families.items():
            predictions[label] = {name: [forecast(item, values[:4]) for item in items] for name, values in signals.items()}
            scores[label] = {name: [total_error(pred, signals[name][4:]) for pred, _ in ref]
                             for name, ref in predictions[label].items()}
        for target in names:
            data = signals[target]
            donors = [name for name in names if name != target]
            record = {"identity": upstream["rows"][target]["identity"], "donors": donors, "issue_surface_C": data[:4],
                      "observed_target_C": data[4:], "one_state_incompatible": Q(
                          upstream["rows"][target]["minimum_error_K"][0]) > Q(1, 4), "forecasts": {}}
            for label, items in families.items():
                candidate_scores = zip(*(scores[label][d] for d in donors), strict=True)
                base, index = min((sum(losses), i) for i, losses in enumerate(candidate_scores))
                pred, fit_error = predictions[label][target][index]
                record["forecasts"][label] = {"retentions": items[index][0], "donor_mae_K": base/(5*len(donors)),
                                               "predicted_C": pred, "prefix_error_K": fit_error}
            linear, error = predictions["one_mode"][target][-1]
            record["forecasts"]["linear"] = {"predicted_C": linear, "prefix_error_K": error}
            record["forecasts"]["persistence"] = {"predicted_C": [data[3]]*5}
            rows[target] = record
    return marker | {"issue_times_s": plan["issue_times_s"], "target_times_s": plan["target_times_s"],
                     "candidate_counts": {key: len(value) for key, value in families.items()},
                     "rows": rows, "summary": summarize(plan, rows)}


def summarize(plan, rows):
    groups = defaultdict(list)
    for row in rows.values():
        m, _, chamber, rate = row["identity"]
        groups[m, chamber, rate].append(row)

    def metrics(roles):
        bands = {}
        for label in ("one_mode", "two_modes", "linear", "persistence"):
            errors = [[abs(Q(v)-Q(y)) for v, y in zip(row["forecasts"][label]["predicted_C"], row["observed_target_C"],
                                                     strict=True)] for row in roles]
            bands[label] = {"mae_K": {str(t): sum(sample)/len(roles)
                                      for t, sample in zip(plan["target_times_s"], zip(*errors, strict=True), strict=True)},
                            "maximum_at_240s_K": max(series[-1] for series in errors)}
        contrasts = [abs(Q(r["forecasts"]["two_modes"]["predicted_C"][-1])-Q(r["observed_target_C"][-1]))
                     -abs(Q(r["forecasts"]["one_mode"]["predicted_C"][-1])-Q(r["observed_target_C"][-1])) for r in roles]
        return {"traces": len(roles), "metrics": bands, "two_modes_better_at_240s": sum(c < 0 for c in contrasts),
                "equal_at_240s": sum(c == 0 for c in contrasts), "two_modes_worse_at_240s": sum(c > 0 for c in contrasts)}

    pooled = metrics(list(rows.values()))
    all_groups = {f"{m}/{t}C/{r}C_rate": metrics(group) for (m, t, r), group in sorted(groups.items())}
    def improves(data):
        report = data["metrics"]
        return report["two_modes"]["mae_K"]["240"] < report["one_mode"]["mae_K"]["240"]
    return {"pooled": pooled, "groups": all_groups,
            "previous_one_state_exclusions": metrics([r for r in rows.values() if r["one_state_incompatible"]]),
            "groups_improved_at_240s": sum(improves(g) for g in all_groups.values()),
            "consistent_benefit_criterion": improves(pooled) and all(improves(g) for g in all_groups.values())}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--producer-root", type=Path, default=OWNER.parent / prior.PRODUCER)
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, freeze = bind(args.producer_root)
    if args.action == "seal":
        need(not OUT.exists(), "fresh held-out forecast")
        claim(FREEZE, freeze)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == freeze and digest(FREEZE) == args.freeze_sha256, "pinned thermal forecast method")
    marker = {"study": freeze["study"], "freeze_sha256": args.freeze_sha256,
              "producer_grid_sha256": freeze["producer_grid_sha256"]}
    first, study = OUT / "first-attempt.json", OUT / "study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first, marker)
        claim(study, evaluate(*inputs, marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned thermal forecast result")
    if args.action == "replay":
        need(study.read_bytes() == encode(evaluate(*inputs, marker)), "byte-identical thermal forecast replay")
        print(args.study_sha256)
    else:
        from audit_forecast import audit
        sys.stdout.buffer.write(encode(audit(*inputs, read(study), marker) | {"study_sha256": args.study_sha256}))


if __name__ == "__main__":
    main()
