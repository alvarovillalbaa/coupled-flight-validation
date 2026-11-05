"""Prepare, freeze, execute and recompute one bounded synthetic study."""

import argparse
from datetime import datetime, timezone
import platform
import random
import subprocess
import time
from common import ROOT, read, write, sha, check_freeze
from coupled_flight.contracts import graph
from coupled_flight.evidence import validate_model
from coupled_flight.model import ARMS, simulate

FAMILIES = ("level", "climb", "climb_descent", "hot_resistive", "cold_degraded", "gust_localization", "delay_derating")


def prepare(stage):
    destination = ROOT/f"scenario_library/{stage}.json"
    if destination.exists():
        raise ValueError("inputs already exist; use a new version")
    worlds = [0] if stage == "pilot" else list(range(1, 9))
    scenarios = []
    for world in worlds:
        rng = random.Random(906000 + world)
        perturb = rng.uniform(-2, 2)
        jitter = [rng.uniform(-0.05, 0.05) for _ in range(121)]
        for family in FAMILIES:
            for heat in (0, 1):
                for resistance in (0, 1):
                    ambient = (310 if family == "hot_resistive" else 263 if family == "cold_degraded" else 295) + perturb + 12*heat
                    initial_z = 100.
                    targets = [{"time_s": 0, "altitude_m": initial_z if family == "level" else 160.}]
                    if family == "climb_descent":
                        targets.append({"time_s": 60, "altitude_m": 110.})
                    faults = {
                        "hot_resistive": [{"time_s": 40, "type": "derate", "value": .8}],
                        "cold_degraded": [{"time_s": 40, "type": "derate", "value": .7}],
                        "gust_localization": [{"time_s": 30, "type": "gust", "value": -.4}, {"time_s": 40, "type": "sensor_bias", "value": 8}, {"time_s": 70, "type": "sensor_dropout", "value": 1}],
                        "delay_derating": [{"time_s": 30, "type": "delay", "value": 3}, {"time_s": 50, "type": "derate", "value": .6}],
                    }.get(family, [])
                    scenarios.append({"schema": "ae06-scenario-v1", "scenario_id": f"{stage}-w{world}-{family}-h{heat}r{resistance}",
                        "world": world, "family": family, "factors": {"heat": heat, "resistance": resistance}, "frame": "ENU", "clock": "simulation",
                        "duration_s": 120, "ambient_K": ambient, "resistance_scale": 1+0.6*resistance+(0.4 if family == "cold_degraded" else 0),
                        "initial": {"z_m": initial_z, "vz_m_s": 0, "soc": .9-0.01*world, "temperature_K": ambient},
                        "targets": targets, "faults": faults, "jitter_s": jitter,
                        "seed": 906000+world, "stop": {"minimum_soc": .1, "temperature_limit_K": 340}})
    write(f"scenario_library/{stage}.json", scenarios)
    if not (ROOT/"examples/graph.json").exists():
        write("examples/graph.json", graph())
        write("examples/scenario.json", scenarios[4])
    protocol = {"protocol_id": f"ae06-{stage}-v1", "stage": stage, "evidence_class": "synthetic_fixture", "worlds": worlds,
        "families": list(FAMILIES), "arms": list(ARMS), "factorial": {"heat_delta_K": 12, "resistance_delta": .6},
        "primary_endpoint": "chemical energy J over the scheduled 120 s; stops remain in counts",
        "hypotheses": {"H1": "joint heat/resistance has a non-additive energy effect in the finite toy system", "H2": "two-node refinement is not uniformly closer to the common one-node numerical reference", "H3": "claim domains reject unsupported physical extrapolation; no reviewer effectiveness study"},
        "primary_contrast": "energy interaction E11-E10-E01+E00, coupled arm, by scenario family",
        "minimum_effect_J": 100, "independent_unit": "synthetic world block; families and factorial cells paired within world",
        "sample_size": "pilot has one world for numerical/resource screening; main enumerates 8 prespecified synthetic world blocks, 7 families, 4 cells. Finite-grid description, no population power/reliability claim",
        "steps_s": [.5, .25], "reference": {"solver": "independent Heun", "step_s": .125, "physical_truth": False},
        "numerical_gates": {"analytic_relative": .001, "primary_refinement_relative": .01, "cross_code_energy_relative": .001},
        "claim_thresholds": {"energy_J": 500, "tracking_m": 5, "temperature_K": 2},
        "uncertainty": {"solver": "absolute paired .5/.25 endpoint difference", "parameter": "two-node conductance x0.5/x2 sensitivity, uncalibrated", "measurement": "unavailable", "model_discrepancy": "paired differences to synthetic one-node Heun reference; never sensor error", "dependency": "hot/resistance factorial paired; same jitter and world draw; no independence of timestamps", "stochastic": "world range, descriptive, no confidence level"},
        "analysis": "per-family full discrepancy distributions and world ranges; inclusive overlap is indeterminate; no multiple-testing significance claims",
        "split_policy": "pilot world 0 and main worlds 1..8 disjoint; no fitted physical parameters; observation importer prohibits calibration/evaluation campaign overlap",
        "failure_policy": "retain every scheduled attempt including stops and exceptions; no retry, exclusions or replacement",
        "stopping": "execute all frozen slots once; no outcome-based early stopping",
        "budget": {"max_wall_time_s": 120, "provider_calls": 0, "spend_EUR": 0},
        "calibration_campaigns": [], "validation_campaigns": [], "no_independent_validation_evidence": True}
    write(f"experiments/{stage}-protocol.json", protocol)


def freeze(stage):
    path = ROOT/f"experiments/{stage}-freeze.json"
    if path.exists():
        raise ValueError("freeze already exists")
    files = [str(p.relative_to(ROOT)) for folder in ("src", "scripts", "tests/unit", "model_cards", "examples")
             for p in (ROOT/folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    files += [f"scenario_library/{stage}.json", f"experiments/{stage}-protocol.json", "environment.json", "docs/sources/zip-digests.json"]
    write(f"experiments/{stage}-freeze.json", {"frozen_at": datetime.now(timezone.utc).isoformat(),
        "code_revision": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "files": {p: sha(p) for p in sorted(files)}})


def execute(stage):
    check_freeze(stage)
    scenarios = read(f"scenario_library/{stage}.json")
    model = read("model_cards/electric-vertical-v1.json")
    validate_model(model)
    card, coupling = model["parameters"], read("examples/graph.json")
    rows, references = [], []
    started = time.monotonic()
    budget = read(f"experiments/{stage}-protocol.json")["budget"]["max_wall_time_s"]
    for s in scenarios:
        reference = simulate(s, card, coupling, "coupled", .125, "heun")
        cross_code = simulate(s, card, coupling, "coupled", .125, "rk4")
        references.append({"scenario_id": s["scenario_id"], "reference": reference, "cross_code": cross_code})
        for arm in ARMS:
            row = {"scenario_id": s["scenario_id"], "world": s["world"], "family": s["family"], "factors": s["factors"], "arm": arm}
            if time.monotonic() - started > budget:
                rows.append({**row, "status": "unattempted", "reason": "wall_time_budget"})
                continue
            try:
                solver = "rk4" if arm == "two_node" else "euler"
                base = simulate(s, card, coupling, arm, .5, solver, keep_trace=s == scenarios[0])
                refined = simulate(s, card, coupling, arm, .25, solver)
                sensitivity = []
                if arm == "two_node":
                    for scale in (.5, 2):
                        modified = dict(card, core_surface_W_K=card["core_surface_W_K"]*scale)
                        sample = simulate(s, modified, coupling, arm, .5, solver)
                        sensitivity.append({key:sample[key] for key in ("energy_J", "tracking_rmse_m", "peak_temperature_K")})
                rows.append({**row, "status": "valid", "base": base, "refined": refined, "parameter_sensitivity": sensitivity})
            except (ValueError, ArithmeticError) as exc:
                rows.append({**row, "status": "failed", "reason": type(exc).__name__+": "+str(exc)})
    return {"protocol_id": f"ae06-{stage}-v1", "scheduled_count": len(scenarios)*len(ARMS), "rows": rows, "references": references}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=("prepare", "freeze", "run", "replay"))
    p.add_argument("stage", choices=("pilot", "main"))
    args = p.parse_args()
    if args.action == "prepare":
        prepare(args.stage)
    elif args.action == "freeze":
        freeze(args.stage)
    else:
        before = time.monotonic()
        started_at = datetime.now(timezone.utc).isoformat()
        result = execute(args.stage)
        if args.action == "replay":
            if result != read(f"results/{args.stage}/study.json.gz"):
                raise ValueError("recomputed study differs")
        else:
            if (ROOT/f"results/{args.stage}/study.json.gz").exists():
                raise ValueError("results exist; use replay or a new version")
            write(f"results/{args.stage}/study.json.gz", result)
            write(f"results/{args.stage}/execution.json", {"started_at":started_at,"completed_at": datetime.now(timezone.utc).isoformat(), "elapsed_wall_s": time.monotonic()-before, "python": platform.python_version(), "platform": platform.platform(), "provider_calls": 0, "spend_EUR": 0})
        print(args.action, args.stage, result["scheduled_count"], "slots")
