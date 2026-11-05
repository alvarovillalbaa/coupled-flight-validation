"""Deterministic family-specific discrepancy dossiers and interaction contrasts."""

import argparse
from statistics import mean
from common import ROOT, read, write, check_freeze
from coupled_flight.evidence import disposition
from coupled_flight.model import ARMS
from study import FAMILIES

METRICS = {"energy_J": ("energy_J", "J", 500), "tracking_m": ("tracking_rmse_m", "m", 5), "temperature_K": ("peak_temperature_K", "K", 2)}


def analyze(stage):
    check_freeze(stage)
    study = read(f"results/{stage}/study.json.gz")
    references = {r["scenario_id"]: r for r in study["references"]}
    rows = study["rows"]
    valid = [r for r in rows if r["status"] == "valid"]
    dossiers, interactions = [], []
    for arm in ARMS:
        for family in FAMILIES:
            subset = [r for r in valid if r["arm"] == arm and r["family"] == family]
            for metric, (key, unit, threshold) in METRICS.items():
                discrepancies = [r["base"][key] - references[r["scenario_id"]]["reference"][key] for r in subset]
                solver_bounds = [abs(r["base"][key] - r["refined"][key]) for r in subset]
                parameter_bounds = [max(abs(x[key]-r["base"][key]) for x in r["parameter_sensitivity"]) if r["parameter_sensitivity"] else 0 for r in subset]
                lower = [max(0, abs(d)-u-p) for d,u,p in zip(discrepancies, solver_bounds, parameter_bounds)]
                upper = [abs(d)+u+p for d,u,p in zip(discrepancies, solver_bounds, parameter_bounds)]
                interval = [min(lower), max(upper)] if lower else None
                dossiers.append({"claim_id": f"{arm}-{family}-{metric}", "arm": arm, "family": family, "metric": metric, "unit": unit,
                    "intended_use": "agreement with a frozen common one-node synthetic solver in this finite scenario grid",
                    "domain": {"scenario_ids": [r["scenario_id"] for r in subset], "frame": "vertical ENU", "duration_s": 120},
                    "discrepancy_distribution": discrepancies, "mean_signed_discrepancy": mean(discrepancies) if discrepancies else None,
                    "uncertainty_budget": {"solver_absolute": solver_bounds, "parameter_absolute": parameter_bounds,
                        "measurement": None, "physical_model_discrepancy": "unbounded; no observations", "random_world_variability": "full paired world range, descriptive", "dependence": "shared world and jitter; components summed conservatively, no independent Gaussian assumptions"},
                    "error_interval": interval, "interval_semantics": "finite-grid envelope, no population confidence coverage",
                    "acceptance_boundary": threshold, "disposition": disposition(interval, threshold) if interval else "indeterminate",
                    "verification_evidence": ["verification/analytic.json", f"results/{stage}/study.json.gz"],
                    "validation_comparison": "cross-code only; not physically validated", "physical_validation": False})
            by_world = {}
            for r in subset:
                by_world.setdefault(r["world"], {})[tuple(r["factors"][k] for k in ("heat", "resistance"))] = r["base"]["energy_J"]
            values = [cells[(1,1)]-cells[(1,0)]-cells[(0,1)]+cells[(0,0)] for cells in by_world.values() if len(cells) == 4]
            interactions.append({"arm": arm, "family": family, "world_interactions_J": values, "world_count": len(values),
                "mean_J": mean(values) if values else None, "range_J": [min(values), max(values)] if values else None,
                "minimum_effect_J": 100, "scope": "finite synthetic grid; timestamps/families are not independent trials"})
    refinement = [abs(r["base"]["energy_J"]-r["refined"]["energy_J"])/max(1,abs(r["refined"]["energy_J"])) for r in valid]
    cross = [abs(r["reference"]["energy_J"]-r["cross_code"]["energy_J"])/max(1,abs(r["reference"]["energy_J"])) for r in references.values()]
    higher_better = 0
    pairs = 0
    indexed = {(r["scenario_id"],r["arm"]):r for r in valid}
    for sid, reference in references.items():
        if all((sid,a) in indexed for a in ("coupled", "two_node")):
            pairs += 1
            ref = reference["reference"]["energy_J"]
            higher_better += abs(indexed[(sid,"two_node")]["base"]["energy_J"]-ref) < abs(indexed[(sid,"coupled")]["base"]["energy_J"]-ref)
    return {"protocol_id": study["protocol_id"], "counts": {"scheduled": len(rows), "attempted": sum(r["status"] != "unattempted" for r in rows),
        "valid": len(valid), "failed": sum(r["status"] == "failed" for r in rows), "unattempted": sum(r["status"] == "unattempted" for r in rows)},
        "independent_world_blocks": len({r["world"] for r in rows}), "dossiers": dossiers, "interactions": interactions,
        "maximum_primary_refinement_relative": max(refinement), "primary_refinement_gate": max(refinement) < .01,
        "maximum_cross_code_energy_relative": max(cross), "cross_code_gate": max(cross) < .001,
        "higher_fidelity_closer_to_synthetic_reference": {"count": higher_better, "paired_scenarios": pairs, "physical_prediction_comparison": False},
        "physical_validation": {"disposition": "indeterminate", "reason": "no independent validation evidence", "observation_campaigns": [], "measurement_uncertainty": None},
        "supported_uses": ["software verification", "coupling sensitivity exploration", "finite-grid cross-code comparison"],
        "unsupported_uses": ["aircraft design acceptance", "flight operations", "certification", "physical prediction accuracy", "human reviewer effectiveness"]}


def figure(result):
    points = [r for r in result["interactions"] if r["arm"] == "coupled"]
    scale = max(100, max(abs(x) for r in points for x in r["range_J"]))
    elements = ['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="360" viewBox="0 0 900 360">', '<rect width="900" height="360" fill="white"/>', '<text x="20" y="28" font-size="18">Heat × resistance energy interaction: synthetic world ranges (J)</text>', '<line x1="540" x2="540" y1="45" y2="310" stroke="gray"/>']
    for i,r in enumerate(points):
        y = 65+i*35
        lo,hi = r["range_J"]
        x = lambda v: 540+v/scale*270
        elements += [f'<text x="20" y="{y+5}" font-size="14">{r["family"]}: {r["mean_J"]:.1f} J</text>', f'<line x1="{x(lo):.2f}" x2="{x(hi):.2f}" y1="{y}" y2="{y}" stroke="#2563eb" stroke-width="4"/>', f'<circle cx="{x(r["mean_J"]):.2f}" cy="{y}" r="4" fill="#172554"/>']
    return ("\n".join(elements)+"\n</svg>\n").encode()


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("stage", choices=("pilot","main")); p.add_argument("--check", action="store_true")
    args = p.parse_args(); result = analyze(args.stage)
    if args.check:
        assert result == read(f"reports/{args.stage}/dossier.json")
        assert figure(result) == (ROOT/f"reports/{args.stage}/interactions.svg").read_bytes()
    else:
        if (ROOT/f"reports/{args.stage}/dossier.json").exists(): raise ValueError("analysis exists; use --check")
        write(f"reports/{args.stage}/dossier.json", result)
        (ROOT/f"reports/{args.stage}/interactions.svg").write_bytes(figure(result))
    print(args.stage, result["counts"], "refinement", result["maximum_primary_refinement_relative"])
