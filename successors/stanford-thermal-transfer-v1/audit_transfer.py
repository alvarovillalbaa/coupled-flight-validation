"""Reconstruct every condition-transfer choice with independent prefix solving."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
import json

from audit_forecast import design, predict
from run_transfer import MODES, encode, need, summary


def admitted(arm, cond, target):
    a,b = (x == y for x,y in zip(cond,target,strict=True))
    return {"matched":a and b, "new_chamber":not a and b,
            "new_rate":a and not b, "new_chamber_and_rate":not a and not b,
            "other_conditions_mean":not (a and b), "other_conditions_minimax":not (a and b)}[arm]


def choose(donor_conditions, score, maximum):
    def rank(index):
        losses = [sum(score[trace][index] for trace in group)/25 for group in donor_conditions]
        group_mean = sum(losses)/len(losses)
        objective = (max(losses),group_mean) if maximum else (group_mean,)
        return objective, index, group_mean, max(losses)

    return min(rank(i) for i in range(len(next(iter(score.values())))))[1:]


def decoded_forecast(output):
    return tuple(map(Q,output["retentions"])),list(map(Q,output["predicted_C"]))


def audit(plan, earlier, grid, outer, blend, result, marker):
    need(all(result[key] == v for key,v in marker.items())
         and result["rows"].keys() == grid["rows"].keys() == outer["rows"].keys()
         and result["issue_times_s"] == outer["issue_times_s"] and result["target_times_s"] == outer["target_times_s"],
         "same measured and frozen forecast roster")
    rates = tuple(map(Q,earlier["retention_grid"]))
    n = len(earlier["times_s"])
    choices = {"one_mode":[(x,) for x in (*rates,Q(1))],
               "two_modes":list(combinations(rates,2))}
    models = {k:[design(pair,n) for pair in options] for k,options in choices.items()}
    roster = defaultdict(dict)
    identities = {}
    for name,row in grid["rows"].items():
        identities[name] = row["identity"]
        roster[row["identity"][0]][name] = list(map(Q,row["grid_surface_C"]))
    counts = Counter()
    for name, signals in roster.items():
        cohorts = defaultdict(list)
        cases = defaultdict(list)
        for trace in signals:
            model,cell,t,r = identities[trace]
            need(model == name, "same cell model")
            cohorts[t,r].append(trace)
            cases[cell].append(trace)
        need(len(cohorts) == len(cases) == 6 and all(len(g) == 6 for g in (*cases.values(),*cohorts.values())),
             "literal crossed specimen and condition roster")
        for label in MODES:
            predictions = {trace:[predict(model,values)[0] for model in models[label]] for trace,values in signals.items()}
            loss = {trace:[sum(abs(y-x) for x,y in zip(forecast,values[4:],strict=True)) for forecast in predictions[trace]]
                    for trace,values in signals.items()}
            counts["candidate_prefix_solves"] += len(signals)*len(models[label])
            for cell,targets in sorted(cases.items()):
                held_out = set(targets)
                shifted = loss.copy()
                for trace in targets:
                    shifted[trace] = [sum(abs(y+1000-x) for x,y in zip(pred,signals[trace][4:],strict=True))
                                      for pred in predictions[trace]]
                    need(shifted[trace] != loss[trace], "changed all target-cell late observations")
                for trace in targets:
                    _,_,chamber,rate = identities[trace]
                    target = (chamber,rate)
                    row = result["rows"][trace]
                    need(row["identity"] == identities[trace] and list(map(Q,row["observed_target_C"])) == signals[trace][4:],
                         "held-out observed readback")
                    need(row["predictions"].keys() == plan["donor_strata_counts"].keys(), "complete transfer arms")
                    for arm,arm_predictions in row["predictions"].items():
                        conditions = [coord for coord in sorted(cohorts) if admitted(arm,coord,target)]
                        donors = [sorted(set(cohorts[coord])-held_out) for coord in conditions]
                        need([list(coord) for coord in conditions] == arm_predictions["donor_conditions"]
                             and len(donors) == plan["donor_strata_counts"][arm]
                             and all(len(names) == 5 and not held_out.intersection(names) for names in donors),
                             "complete donor strata with target cell removed throughout")
                        index,mean,worst = choose(donors,loss,arm.endswith("minimax"))
                        # Re-run the exact choice when all six held-out tails have changed.
                        need(choose(donors,shifted,arm.endswith("minimax")) == (index,mean,worst),
                             "target cell tails cannot feed rate choice")
                        value = arm_predictions[label]
                        retentions,forecast = decoded_forecast(value)
                        need(retentions == choices[label][index] and forecast == predictions[trace][index]
                             and mean == Q(value["mean_donor_mae_K"]) and worst == Q(value["maximum_condition_donor_mae_K"]),
                             "literal selected rates, condition errors and held-out tail")
                        changed = [*signals[trace][:4],*(y+1000 for y in signals[trace][4:])]
                        need(predict(models[label][index],changed)[0] == forecast, "fixed causal prefix forecast")
                        if arm == "matched":
                            need((retentions,forecast) == decoded_forecast(outer["rows"][trace]["forecasts"][label]),
                                 "matched modal result is the archived forecast")
                            counts["matched_modes_recovered"] += 1
                        counts["held_out_rate_choices"] += 1
                        counts["held_out_cell_tail_controls"] += 1
        counts["cells"] += len(cases)
        counts["traces"] += len(signals)
        for trace in signals:
            for arm,card in result["rows"][trace]["predictions"].items():
                a,b = (list(map(Q,card[k]["predicted_C"])) for k in MODES)
                half = list(map(Q,card["half_weight"]["predicted_C"]))
                need(all(2*z == x+y for x,y,z in zip(a,b,half,strict=True)), "literal fixed average")
                if arm == "matched":
                    need(half == list(map(Q,blend["rows"][trace]["half_weight_predicted_C"])),
                         "matched fixed average is the archived forecast")
                counts["fixed_averages_checked"] += 1
    expected = json.loads(encode(summary(result["rows"],Q(plan["late_underprediction_threshold_K"]))))
    need(counts["cells"] == plan["expected_cells"] and counts["traces"] == plan["expected_traces"]
         and result["summary"] == expected, "complete condition and specimen metrics")
    return {"status":"PASS","counts":dict(counts)}
