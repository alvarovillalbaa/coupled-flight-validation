"""Bound the propagation of early-reading errors through fixed thermal forecasts."""

import argparse
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
ROOT = OWNER.parent
PARENT = HERE.with_name("stanford-thermal-transfer-v1")
RECEIPT = OWNER / "docs/results/2026/12-03/stanford-thermal-transfer-verification.json"
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"

sys.path.insert(0,str(PARENT))
import run_transfer as parent
from run_forecast import candidate, forecast, claim, digest, encode, need, read

EARLY = tuple(range(4))
UNITS = tuple(tuple(Q(i == j) for j in EARLY) for i in EARLY)


def bind(producer):
    plan = read(HERE/"protocol.json")
    receipt = read(RECEIPT)
    pin = plan["transfer_receipt_sha256"]
    need(pin == digest(RECEIPT) and receipt["byte_identical_replay"] and receipt["gitless"] and
         receipt["status"] == receipt["independent_audit"]["status"] == "PASS", "verified transfer source")
    sources = receipt["files_sha256"] | {str(RECEIPT.relative_to(ROOT)):pin}
    owners = {OWNER.name:OWNER,"storage-density":producer.resolve(strict=True)}
    for path, expected in sources.items():
        repo,*rest = Path(path).parts
        root = owners[repo]
        src = root.joinpath(*rest)
        need(src.resolve() == src and src.is_relative_to(root) and digest(src) == expected, "confined verified inputs")
    _,_,grid,forecast_source,_,transfer_method = parent.bind(producer)
    transfer_result = PARENT/"results/study.json"
    need(read(parent.FREEZE) == transfer_method and digest(parent.FREEZE) == receipt["freeze_sha256"] and
         digest(transfer_result) == receipt["study_sha256"], "same audited donor rates and targets")
    files = ("README.md","protocol.json","run_prefix_error.py","audit_prefix_error.py")
    method = {"study":plan["study"],"source_sha256":sources,"files_sha256":{n:digest(HERE/n) for n in files}}
    return plan,grid,forecast_source,read(transfer_result),method


def dot(a,b):
    return sum(x*y for x,y in zip(a,b,strict=True))


@lru_cache(maxsize=256)
def linear_maps(n, rates):
    model = candidate(n,*rates)
    if len(rates) == 2:
        return tuple(zip(*(forecast(model,e)[0] for e in UNITS),strict=True))
    _,basis,_,supports = model
    forms = []
    for ids,weights in supports:
        i,j,_ = ids
        omitted, = set(EARLY)-set(ids)
        mass = sum(map(abs,weights))
        contrast = [Q(0)]*4
        for k,w in zip(ids,weights,strict=True):
            contrast[k] = w/mass
        y0,y1 = ([v-(1 if w>0 else -1)*c for v,c in zip(UNITS[k],contrast,strict=True)]
                 for k,w in zip((i,j),weights[:2],strict=True))
        slope = [(b-a)/(basis[j]-basis[i]) for a,b in zip(y0,y1,strict=True)]
        rows = [tuple(a+b*(x-basis[i]) for a,b in zip(y0,slope,strict=True)) for x in basis]
        missing = [a-b for a,b in zip(UNITS[omitted],rows[omitted],strict=True)]
        planes = [tuple(a+sign*b for a,b in zip(contrast,missing,strict=True)) for sign in (-1,1)]
        need(all(sum(row) == 1 for row in rows), "common offset passes unchanged")
        forms.append((planes,rows[4:]))
    return forms


def vertices(box, planes):
    a,b = planes
    yield from product(*box)
    for k in EARLY:
        for fixed in product(*(box[j] if j != k else (Q(0),) for j in EARLY)):
            for h in planes:
                if h[k]:
                    x = -dot(h,fixed)/h[k]
                    if box[k][0] <= x <= box[k][1]:
                        yield (*fixed[:k],x,*fixed[k+1:])
    for i,j in combinations(EARLY,2):
        det = a[i]*b[j]-a[j]*b[i]
        if not det:
            continue
        for fixed in product(*(box[k] if k not in (i,j) else (Q(0),) for k in EARLY)):
            ra,rb = -dot(a,fixed),-dot(b,fixed)
            x,y = (ra*b[j]-a[j]*rb)/det,(a[i]*rb-ra*b[i])/det
            if box[i][0] <= x <= box[i][1] and box[j][0] <= y <= box[j][1]:
                point = list(fixed)
                point[i],point[j] = x,y
                yield tuple(point)


def intervals(early, radius, one, two):
    box = [(y-radius,y+radius) for y in early]
    one_points,blend_points = [],[]
    for planes,alpha in one:
        beta = [tuple((a+b)/2 for a,b in zip(row,other,strict=True)) for row,other in zip(alpha,two,strict=True)]
        for point in set(vertices(box,planes)):
            if dot(planes[0],point)*dot(planes[1],point) >= 0:
                one_points.append([dot(row,point) for row in alpha])
                blend_points.append([dot(row,point) for row in beta])
    need(one_points and blend_points, "nonempty union of attaining prefix supports")
    one_band,blend_band = ([[min(v),max(v)] for v in zip(*points,strict=True)] for points in (one_points,blend_points))
    two_band = []
    for row in two:
        center = dot(row,early)
        spread = radius*sum(map(abs,row))
        two_band.append([center-spread,center+spread])
    return {"one_mode":one_band,"two_modes":two_band,"half_weight":blend_band}


def summarize(plan, traces, times):
    result = {}
    threshold = Q(plan["underprediction_threshold_K"])
    for arm in plan["arms"]:
        by_radius = result[arm] = {}
        for rad in plan["radius_K"]:
            cards = by_radius[rad] = {}
            for mode in plan["modes"]:
                metrics = []
                for i,t in enumerate(times):
                    samples = [(row["observed_C"][i],row["arms"][arm][rad][mode][i],
                                row["arms"][arm]["0"][mode][i][0]) for row in traces.values()]
                    metrics.append({"time_s":t,
                        "independent_worst_mean_absolute_error_K":sum(max(abs(lo-y),abs(hi-y)) for y,(lo,hi),_ in samples)/len(samples),
                        "common_worst_mean_absolute_error_K":sum(abs(p-y)+Q(rad) for y,_,p in samples)/len(samples),
                        "mean_independent_width_K":sum(hi-lo for _,(lo,hi),_ in samples)/len(samples),
                        "independent_possible_underprediction_count":sum(y-lo > threshold for y,(lo,hi),_ in samples)})
                cards[mode] = metrics
    return result


def build(plan, grid, forecast_source, transfer, marker):
    sizes = [len(transfer[k]) for k in ("issue_times_s","target_times_s")]
    need(sizes == [4,5] and transfer["rows"].keys() == grid["rows"].keys() == forecast_source["rows"].keys(),
         "same raw prefix and held-out traces")
    n = sum(sizes)
    traces = {}
    for name,row in transfer["rows"].items():
        data = list(map(Q,grid["rows"][name]["grid_surface_C"]))
        early,late = data[:4],data[4:]
        need(late == list(map(Q,row["observed_target_C"])) and early == list(map(Q,forecast_source["rows"][name]["issue_surface_C"])),
             "identical temperatures at issue and at evaluation")
        record = {"identity":row["identity"],"observed_C":late,"arms":{}}
        for arm in plan["arms"]:
            base = row["predictions"][arm]
            one,two = (linear_maps(n,tuple(map(Q,base[k]["retentions"]))) for k in ("one_mode","two_modes"))
            need(all(sum(r) == 1 for r in two), "two-mode common offset passes unchanged")
            baseline = {k:[[Q(x),Q(x)] for x in base[k]["predicted_C"]] for k in plan["modes"]}
            need(intervals(early,Q(0),one,two) == baseline, "same pinned nominal forecasts")
            record["arms"][arm] = {rad:intervals(early,Q(rad),one,two) if Q(rad)>0 else baseline for rad in plan["radius_K"]}
        traces[name] = record
    need(len(traces) == plan["expected_traces"] and len({tuple(r["identity"][:2]) for r in traces.values()}) ==
         plan["expected_cells"], "complete distinct cell identities")
    times = transfer["target_times_s"]
    return marker | {"times_s":times,"rows":traces,"summary":summarize(plan,traces,times)}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--producer-root",type=Path,required=True)
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, method = bind(args.producer_root)
    if args.action == "seal":
        need(not OUT.exists(), "fresh prefix-error study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    need(read(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned thermal prefix-error method")
    marker = {"study":method["study"],"freeze_sha256":args.freeze_sha256}
    first,study = OUT/"first-attempt.json",OUT/"study.json"
    if args.action == "capture":
        OUT.mkdir()
        claim(first,marker)
        claim(study,build(*inputs,marker))
        print(digest(study))
        return
    need(read(first) == marker and digest(study) == args.study_sha256, "pinned thermal prefix-error outcome")
    if args.action == "replay":
        need(encode(build(*inputs,marker)) == study.read_bytes(), "byte-identical prefix-error replay")
        print(args.study_sha256)
    else:
        from audit_prefix_error import audit
        sys.stdout.buffer.write(encode(audit(*inputs,read(study),marker) | {"study_sha256":args.study_sha256}))


if __name__ == "__main__":
    main()
