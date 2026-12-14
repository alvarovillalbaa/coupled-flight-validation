"""Transfer modal thermal rates between chambers and discharge rates."""

import argparse
from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("stanford-thermal-blend-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/stanford-thermal-blend-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"

sys.path.insert(0, str(PARENT))
import run_blend as parent
from run_blend import candidate, claim, digest, encode, need, prepare, read

MODES = ("one_mode", "two_modes")
LABELS = (*MODES, "half_weight")


def bind(producer):
    plan = read(HERE / "protocol.json")
    receipt = read(RECEIPT)
    pin = plan["blend_verification_sha256"]
    need(pin == digest(RECEIPT) and receipt["byte_identical_replay"]
         and receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified nested forecast parent")
    sources = receipt["files_sha256"] | {str(RECEIPT.relative_to(ROOT)): pin}
    owners = {OWNER.name: OWNER, "storage-density": producer.resolve(strict=True)}
    for path, expected in sources.items():
        repo, *rest = Path(path).parts
        root = owners[repo]
        src = root.joinpath(*rest)
        need(src.resolve() == src and src.is_relative_to(root) and digest(src) == expected, "confined verified input")
    earlier, grid, outer, parent_method = parent.bind(producer)
    previous = PARENT / "results/study.json"
    need(digest(previous) == receipt["study_sha256"] and digest(parent.FREEZE) == receipt["freeze_sha256"]
         and read(parent.FREEZE) == parent_method, "same audited early/late forecasts")
    names = ("README.md", "protocol.json", "run_transfer.py", "audit_transfer.py")
    freeze = {"study": plan["study"], "source_sha256": sources,
              "files_sha256": {name: digest(HERE / name) for name in names}}
    return plan, earlier, grid, outer, read(previous), freeze


def conditions_for(target, choices):
    chamber, rate = target
    stratified = {"matched": [target], "new_chamber": [], "new_rate": [], "new_chamber_and_rate": []}
    for t, r in choices:
        if (t,r) == target:
            continue
        if r == rate:
            key = "new_chamber"
        elif t == chamber:
            key = "new_rate"
        else:
            key = "new_chamber_and_rate"
        stratified[key].append((t,r))
    other = [key for key in choices if key != target]
    return stratified | {"other_conditions_mean": other, "other_conditions_minimax": other}


def cohort_losses(errors, names):
    return [sum(col)/(5*len(names)) for col in zip(*(errors[name] for name in names), strict=True)]


def select(losses_by_condition, use_maximum):
    best = None
    for i, losses in enumerate(zip(*losses_by_condition, strict=True)):
        mean = sum(losses) / len(losses)
        worst = max(losses)
        score = (worst, mean, i) if use_maximum else (mean, mean, i)
        if best is None or score < best[0]:
            best = score, mean, worst
    _, mean, worst = best
    return best[0][-1], mean, worst


def mix(a, b):
    return [(x+y)/2 for x,y in zip(a,b,strict=True)]


def summarize_roles(roles, threshold):
    arms = {}
    for arm in roles[0]["predictions"]:
        methods = {}
        for label in LABELS:
            residuals = [[Q(y)-Q(x) for x,y in zip(row["predictions"][arm][label]["predicted_C"],row["observed_target_C"],strict=True)]
                         for row in roles]
            columns = list(zip(*residuals,strict=True))
            methods[label] = {"mae_K":[sum(map(abs,col))/len(col) for col in columns],
                              "maximum_absolute_at_240s_K":max(map(abs,columns[-1])),
                              "maximum_underprediction_at_240s_K":max(Q(0),*columns[-1]),
                              "underpredicted_by_more_than_threshold_at_240s":sum(x>threshold for x in columns[-1])}
        arms[arm] = methods
    return {"traces":len(roles), "metrics":arms}


def summary(rows, threshold):
    groups,cells = defaultdict(list),defaultdict(list)
    for row in rows.values():
        model,cell,temp,rate = row["identity"]
        groups[f"{model}/{temp}C/{rate}C_rate"].append(row)
        cells[f"{model}/{cell}"].append(row)
    all_groups = {name:summarize_roles(c,threshold) for name,c in sorted(groups.items())}
    all_cells = {name:summarize_roles(c,threshold) for name,c in sorted(cells.items())}
    return {"pooled":summarize_roles(list(rows.values()),threshold),
            "by_condition":all_groups, "by_cell":all_cells}


def build(plan, earlier, grid, outer, blend, marker):
    n = len(earlier["times_s"])
    rates = tuple(map(Q,earlier["retention_grid"]))
    families = {"one_mode":[candidate(n,x) for x in (*rates,Q(1))],
                "two_modes":[candidate(n,x,y) for x,y in combinations(rates,2)]}
    grouped = defaultdict(lambda: defaultdict(dict))
    rows = {}
    need(outer["rows"].keys() == grid["rows"].keys() == blend["rows"].keys(), "same pinned empirical roster")
    for name,row in grid["rows"].items():
        model,cell,t,r = row["identity"]
        need(row["status"] == "bounded" and len(row["grid_surface_C"]) == n
             and row["identity"] == outer["rows"][name]["identity"], "same bounded specimen trajectory")
        grouped[model][t,r][cell] = name
    n_cells = 0
    for model,cohorts in sorted(grouped.items()):
        cells = set.intersection(*(set(names) for names in cohorts.values()))
        need(len(cohorts) == 6 and len(cells) == 6 and all(set(group) == cells for group in cohorts.values()),
             "complete repeated-condition cell block")
        n_cells += len(cells)
        signals = {name:list(map(Q,grid["rows"][name]["grid_surface_C"]))
                   for group in cohorts.values() for name in group.values()}
        predictions,errors = prepare(signals,families)
        choices = sorted(cohorts)
        for cell in sorted(cells):
            donors = {cond:[name for id_,name in sorted(group.items()) if id_ != cell] for cond,group in cohorts.items()}
            losses = {label:{cond:cohort_losses(error,neighbors) for cond,neighbors in donors.items()}
                      for label,error in errors.items()}
            for cond,arms in ((key,conditions_for(key,choices)) for key in choices):
                name = cohorts[cond][cell]
                result = {}
                for arm,conditions in arms.items():
                    need(len(conditions) == plan["donor_strata_counts"][arm], "registered condition allocation")
                    modes = {}
                    for label in MODES:
                        i,mean,worst = select([losses[label][condition] for condition in conditions],
                                              arm == "other_conditions_minimax")
                        modes[label] = {"retentions":families[label][i][0], "predicted_C":predictions[label][name][i],
                                        "mean_donor_mae_K":mean, "maximum_condition_donor_mae_K":worst}
                    modes["half_weight"] = {"predicted_C":mix(*(modes[k]["predicted_C"] for k in MODES))}
                    modes["donor_conditions"] = conditions
                    result[arm] = modes
                original = outer["rows"][name]
                for label in MODES:
                    old = original["forecasts"][label]
                    got = result["matched"][label]
                    need(got["retentions"] == tuple(map(Q,old["retentions"])) and got["predicted_C"] == list(map(Q,old["predicted_C"])),
                         "prior matched rates and forecasts recovered")
                need(result["matched"]["half_weight"]["predicted_C"] == list(map(Q,blend["rows"][name]["half_weight_predicted_C"])),
                     "prior matched fixed average recovered")
                rows[name] = {"identity":original["identity"], "observed_target_C":original["observed_target_C"], "predictions":result}
    need(n_cells == plan["expected_cells"] and len(rows) == plan["expected_traces"], "complete cells and traces")
    return marker | {"issue_times_s":outer["issue_times_s"],"target_times_s":outer["target_times_s"],
                     "rows":rows,"summary":summary(rows,Q(plan["late_underprediction_threshold_K"]))}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal","capture","replay","audit"))
    cli.add_argument("--producer-root",type=Path,default=ROOT/"storage-density")
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind(args.producer_root)
    if args.action == "seal":
        need(not OUT.exists(), "fresh temperature/rate transfer study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned thermal transfer method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256,
              "producer_grid_sha256":inputs[-2]["producer_grid_sha256"]}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned thermal transfer result")
    if args.action == "replay":
        need(encode(build(*inputs,marker)) == study.read_bytes(), "byte-identical thermal transfer replay")
        print(args.study_sha256)
    else:
        from audit_transfer import audit
        report = audit(*inputs,read(study),marker)
        sys.stdout.buffer.write(encode(report | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
