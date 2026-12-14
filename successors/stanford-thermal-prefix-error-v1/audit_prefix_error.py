"""Check all attained prefix envelopes in the independent power basis."""

from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product

from audit_forecast import design, elimination
from run_prefix_error import need


def scalar(weights, values):
    return sum(a*b for a,b in zip(weights,values,strict=True))


@lru_cache(maxsize=256)
def readout(rates):
    basis, _ = design(rates,9)
    branches = []
    rank = len(rates)+1
    for domain in combinations(range(4),rank+1):
        system = [list(basis[row])+[Q((-1)**i)] for i,row in enumerate(domain)]
        columns = [elimination(system,[Q(j == k) for j in domain]) if k in domain else [Q(0)]*(rank+1)
                   for k in range(4)]
        bands = [tuple(scalar(row,col[:-1]) for col in columns) for row in basis]
        error = tuple(col[-1] for col in columns)
        need(all(sum(row) == 1 for row in bands), "alternate basis preserves common offsets")
        if rank == 3:
            return bands[4:]
        unused, = set(range(4))-set(domain)
        omission = [Q(i == unused)-v for i,v in enumerate(bands[unused])]
        branches.append((error,omission,bands[4:]))
    return branches


def intersections(box, lines):
    yield from product(*box)
    for extra in (1,2):
        for held in combinations(range(4),4-extra):
            free = tuple(i for i in range(4) if i not in held)
            for normals in combinations(lines,extra):
                system = [[n[k] for k in free] for n in normals]
                if extra == 1:
                    if not system[0][0]:
                        continue
                    order = (0,)
                else:
                    a,b = system
                    if a[0]*b[1] == b[0]*a[1]:
                        continue
                    order = (0,1) if a[0] else (1,0)
                matrix = [system[i] for i in order]
                for fixed in product(*(box[k] for k in held)):
                    rhs = [-sum(normals[i][k]*v for k,v in zip(held,fixed,strict=True)) for i in order]
                    if extra == 1:
                        solved = (rhs[0]/matrix[0][0],)
                    else:
                        a,b = matrix
                        pivot = b[0]/a[0]
                        y = (rhs[1]-pivot*rhs[0])/(b[1]-pivot*a[1])
                        solved = ((rhs[0]-a[1]*y)/a[0],y)
                    point = dict(zip(held,fixed,strict=True)) | dict(zip(free,solved,strict=True))
                    if all(box[k][0] <= point[k] <= box[k][1] for k in free):
                        yield tuple(point[i] for i in range(4))


def check(trace, radius, one, two, saved, count):
    box = tuple((v-radius,v+radius) for v in trace)
    two_corners = [[scalar(weights,value) for weights in two] for value in product(*box)]
    one_corners,half_corners = [],[]
    for error, omitted, rows in one:
        edges = [tuple(x+y for x,y in zip(error,omitted,strict=True)),
                 tuple(x-y for x,y in zip(error,omitted,strict=True))]
        for point in set(intersections(box,edges)):
            if abs(scalar(omitted,point)) <= abs(scalar(error,point)):
                a = [scalar(w,point) for w in rows]
                b = [scalar(w,point) for w in two]
                one_corners.append(a)
                half_corners.append([(x+y)/2 for x,y in zip(a,b,strict=True)])
                count["verified_one_mode_support_vertices"] += 1
    pairs = (("one_mode",one_corners),("two_modes",two_corners),("half_weight",half_corners))
    for mode,corners in pairs:
        bounds = [[min(x),max(x)] for x in zip(*corners,strict=True)]
        need(bounds == [list(map(Q,v)) for v in saved[mode]], "alternate basis matches exact attainable endpoints")
        count["forecast_intervals"] += len(bounds)


def audit(plan, grid, forecast_source, transfer, saved, marker):
    need(all(saved[k] == value for k,value in marker.items()) and transfer["target_times_s"] == saved["times_s"] and
         saved["rows"].keys() == transfer["rows"].keys() == grid["rows"].keys() == forecast_source["rows"].keys(),
         "complete sealed roster and target times")
    q = Q(plan["underprediction_threshold_K"])
    count = Counter()
    stats = {}
    for name,row in saved["rows"].items():
        record = transfer["rows"][name]
        values = tuple(map(Q,grid["rows"][name]["grid_surface_C"]))
        need(row["identity"] == record["identity"] == grid["rows"][name]["identity"] and
             tuple(map(Q,row["observed_C"])) == values[4:] and
             tuple(map(Q,forecast_source["rows"][name]["issue_surface_C"])) == values[:4], "preserved measured values and labels")
        need(set(row["arms"]) == set(plan["arms"]), "same fixed donor arms")
        for arm,arm_card in row["arms"].items():
            old = record["predictions"][arm]
            one,two = (readout(tuple(map(Q,old[m]["retentions"]))) for m in ("one_mode","two_modes"))
            need(arm_card.keys() == set(plan["radius_K"]), "exact registered input boxes")
            for radius,blocks in arm_card.items():
                need(blocks.keys() == set(plan["modes"]), "complete fitting rules")
                d = Q(radius)
                check(values[:4],d,one,two,blocks,count)
                for mode,band in blocks.items():
                    for j,((lo,hi),z,y) in enumerate(zip(band,old[mode]["predicted_C"],values[4:],strict=True)):
                        lower,upper,nominal = Q(lo),Q(hi),Q(z)
                        need(lower <= nominal-d <= nominal+d <= upper, "independent adversary contains both common shifts")
                        key = arm,radius,mode,j
                        entry = stats.setdefault(key,Counter())
                        entry["independent_worst_mean_absolute_error_K"] += max(y-lower,upper-y)
                        entry["common_worst_mean_absolute_error_K"] += abs(nominal-y)+d
                        entry["mean_independent_width_K"] += upper-lower
                        entry["independent_possible_underprediction_count"] += y-lower>q
    need(len(saved["rows"]) == plan["expected_traces"], "complete trace denominator")
    summary = saved["summary"]
    for arm,radius,mode,j in stats:
        cell = summary[arm][radius][mode][j]
        need(cell["time_s"] == saved["times_s"][j], "same horizon identity")
        for key,value in stats[arm,radius,mode,j].items():
            scale = 1 if key.endswith("_count") else len(saved["rows"])
            need(Q(cell[key])*scale == value, "exact aggregate error sensitivity")
    return {"status":"PASS","traces":len(saved["rows"]),"score_cells":len(stats),**count}
