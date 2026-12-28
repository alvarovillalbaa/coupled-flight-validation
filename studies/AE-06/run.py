"""Independent mass-closure checks using only three pinned portable projections."""

from collections import Counter
from decimal import Decimal as D, getcontext
from itertools import product
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PLAN = json.loads((HERE / "protocol.json").read_bytes())
INPUTS = [Path(__file__).resolve(), HERE / "protocol.json"]


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def encode(data):
    return (json.dumps(data, sort_keys=True, allow_nan=False, separators=(",", ":")) + "\n").encode()


getcontext().prec = 42
PORTABLE = HERE / "portable.json"
INPUTS.extend([PORTABLE, HERE / "export.py"])


def admit(raw):
    require(sha256(raw).hexdigest() == PLAN["portable_sha256"], "portable digest")
    bundle = json.loads(raw)
    require(set(bundle) == set(PLAN["producers"]), "producer coverage")
    for key, pin in PLAN["producers"].items():
        row = bundle[key]
        require((row["study"], row["version"], row["sha256"]) ==
                (key, pin["version"], pin["sha256"]), "producer identity")
    return bundle


def require_domain(source, boundary):
    require(source["boundary"] == boundary, "incompatible demand boundary")
    return source["reference"]


def denial_probes(bundle, raw):
    denied = []
    for name, check in (
        ("changed_projection", lambda: admit(raw + b" ")),
        ("shaft_to_jet", lambda: require_domain(bundle["AE-03-E"], "thrust_work")),
        ("jet_to_shaft", lambda: require_domain(bundle["AE-10"], "shaft_work"))
    ):
        try:
            check()
        except ValueError as exc:
            denied.append([name, str(exc)])
        else:
            raise ValueError("unexpected admission of " + name)
    return denied


def dec(value):
    return D(str(value))


def shaft_check(reference, arm, base_mass, space):
    fixed = dec(reference["fixed_kg"])
    ref = fixed + dec(base_mass)
    candidate = dec(arm["prescribed_kg"])
    delta = D("0.00005")
    # Denominator uncertainty includes the two printed input masses.
    low = ref - candidate - 2 * delta
    high = ref - candidate + 2 * delta
    if high <= 0:
        problems = ["no_positive_mass_solution"]
        status = "unsupported"
    else:
        require(low > 0, "rounding obscures mass closure")
        ratio_low, ratio_high = fixed / high, fixed / low
        peak = dec(reference["peak_W"])
        if ratio_low * peak > reference["max_W"]:
            problems = ["shaft demand exceeds map scale domain"]
            status = "unsupported"
        else:
            require(ratio_high * peak <= reference["max_W"], "ambiguous map edge")
            interval = (ratio_low * (candidate - delta), ratio_high * (candidate + delta))
            actual = dec(arm["installed_kg"])
            require(interval[0] - D(".00025") <= actual <= interval[1] + D(".00025"),
                    "installed mass outside independent enclosure")
            cap = reference["system_kg"]
            require(interval[0] > cap or interval[1] <= cap, "ambiguous mass edge")
            volume_cap = dec(reference["system_m3"]) * dec(space)
            volume = dec(arm["installed_m3"])
            require(abs(volume - volume_cap) > D(".000005"), "ambiguous volume edge")
            problems = []
            if interval[0] > cap:
                problems.append("installed_mass")
            if volume > volume_cap:
                problems.append("installed_volume")
            status = "infeasible" if problems else "conditional"
    require((status, problems) == (arm["status"], arm["constraints"]), "shaft screen")
    return status


def shaft_pair(bundle, stage):
    maps = {}
    counts = Counter()
    details = []
    for key in ("AE-03-E", "AE-03-H2"):
        source = bundle[key]
        require_domain(source, "shaft_work")
        maps[key] = {(r["family"], r["km"], r["offset_K"]): r["arms"] for r in source[stage]}
        require(len(maps[key]) == len(source[stage]) == (1 if stage == "pilot" else 12), "shaft keys")
    require(maps["AE-03-E"].keys() == maps["AE-03-H2"].keys(), "mission pairing")
    require(bundle["AE-03-E"]["reference"] == bundle["AE-03-H2"]["reference"], "airframe pairing")
    for mission in sorted(maps["AE-03-E"]):
        baseline = maps["AE-03-E"][mission]["kerosene"]
        statuses = {}
        for key in maps:
            arms = maps[key][mission]
            require(set(arms) == set(PLAN["producers"][key]["labels"]), "arm coverage")
            require(baseline == arms["kerosene"], "unmatched reference")
            for name, arm in arms.items():
                space = PLAN["volume_multiplier"] if name.endswith("/more_space") else 1
                status = shaft_check(bundle[key]["reference"][mission[0]], arm,
                                     baseline["prescribed_kg"], space)
                counts[status] += 1
                counts["lost_on_coupling"] += int(arm["prescribed_status"] == "conditional" and
                                                  status != "conditional")
                statuses[name] = status
        h2 = maps["AE-03-H2"][mission]
        nominal = h2["hydrogen_combustion/nominal"]
        roomy = h2["hydrogen_combustion/more_space"]
        require(all(nominal[k] == roomy[k] for k in ("installed_m3", "installed_kg")),
                "space-only comparison")
        failed = nominal["status"] == "infeasible"
        counts["hydrogen_failed"] += int(failed)
        counts["hydrogen_rescued"] += int(failed and roomy["status"] == "conditional")
        if statuses["250Wh-1x"] != "conditional":
            counts["energy_recovered"] += int(statuses["500Wh-1x"] == "conditional")
            counts["drive_recovered"] += int(statuses["250Wh-2x"] == "conditional")
        details.append({"mission": mission, "status": statuses})
    return dict(counts), details


def commercial(cfg, key, steps, extra=0, space=1):
    km, scenario, body, carrier = key
    airframe = cfg["geometry"][body]
    tech = cfg["technology"][carrier]
    stress = cfg["scenarios"][scenario]
    novel = body != "tube"
    fold = scenario != "no_fold"
    empty = dec(airframe["base_kg"]) * (dec(stress["novel_structure_factor"]) if novel else 1)
    if fold:
        empty += airframe["fold_kg"]
    ld = dec(airframe["ld"]) * (dec(stress["novel_ld_factor"]) if novel else 1)
    gate = airframe["gate_m" if fold else "span_m"]
    gross_fixed = empty + cfg["passengers"] * cfg["kg_per_passenger"]
    electric = carrier == "battery_fan"
    energy = dec(tech["usable_MJ_kg" if electric else "LHV_MJ_kg"])
    g_per_work = D("9.80665") / (energy * 1000000 * dec(tech["efficiency"]))
    climb = g_per_work * cfg["climb_m"]
    horizontal = g_per_work * ((km + cfg["reserve_km"]) * 1000) / ld
    if electric:
        draw = climb + horizontal
    else:
        # Implicit midpoint for residual aircraft mass along route distance.
        # Constant coefficients make the transfer ratio identical at each step.
        half = horizontal / (2 * steps)
        retained = ((1 - half) / (1 + half)) ** steps
        draw = 1 - (1 - climb) * retained
    allowance = 1 - dec(extra) - draw * (1 + dec(tech["tank_kg_kg"]))
    if allowance <= 0:
        return {"failed": ["no_positive_mass_solution"]}
    departure = gross_fixed / allowance
    fuel = draw * departure
    volume = fuel * (1 + dec(tech["volume_fraction"])) / dec(tech["density_kg_m3"])
    expense = (fuel * energy / D("3.6") * dec(tech["EUR_kWh"]) if electric
               else fuel * dec(tech["EUR_kg"]))
    failed = []
    if departure > cfg["mass_limit_kg"]:
        failed.append("mass")
    if volume > cfg["installed_storage_m3"] * dec(space):
        failed.append("volume")
    if gate > cfg["gate_limit_m"]:
        failed.append("gate")
    return dict(failed=failed, departure_kg=departure, storage_kg=fuel, storage_m3=volume,
                MJ_passenger_km=energy * fuel / (km * cfg["passengers"]), energy_cost_EUR=expense)


def audit_airframes(source, stage):
    cfg = require_domain(source, "thrust_work")
    rows = {(r["km"], r["scenario"], r["airframe"], r["carrier"]): r for r in source[stage]}
    cases = ["design"] if stage == "pilot" else cfg["scenarios"]
    expected = set(product(cfg[stage + "_routes_km"], cases, cfg["geometry"], cfg["technology"]))
    require(set(rows) == expected and len(rows) == len(source[stage]), "commercial coverage")
    limits = {"departure_kg": ".0035", "storage_kg": ".0035", "storage_m3": ".000052",
              "MJ_passenger_km": ".00000105", "energy_cost_EUR": ".0051"}
    errors = {k: D(0) for k in limits}
    refinement = D(0)
    counts, decisions = Counter(), []
    for key, r in sorted(rows.items()):
        coarse, fine = [commercial(cfg, key, n) for n in PLAN["steps"]]
        require(coarse["failed"] == fine["failed"] == r["failed"], "commercial screen")
        counts["scheduled"] += 1
        counts["failed"] += int(bool(r["failed"]))
        if "departure_kg" in fine:
            refinement = max(refinement, abs(coarse["departure_kg"] - fine["departure_kg"]))
            for field, tolerance in limits.items():
                delta = abs(fine[field] - dec(r[field]))
                require(delta < D(tolerance), "commercial " + field)
                errors[field] = max(errors[field], delta)
        km, scenario, body, carrier = key
        if carrier == "hydrogen_jet":
            relaxed = commercial(cfg, key, PLAN["steps"][-1], space=PLAN["volume_multiplier"])
            rescued = bool(fine["failed"]) and not relaxed["failed"]
            counts["hydrogen_failed"] += int(bool(fine["failed"]))
            counts["hydrogen_rescued"] += int(rescued)
            decisions.append({"case": key, "original": fine["failed"], "relaxed": relaxed["failed"]})
        if carrier == "jet" and body != "tube":
            ref = commercial(cfg, (km, scenario, "tube", carrier), PLAN["steps"][-1])
            penalty = commercial(cfg, key, PLAN["steps"][-1], extra=PLAN["incremental_mass_fraction"])
            pair = {}
            for label, estimate in (("original", fine), ("extra", penalty)):
                if ref["failed"] or estimate["failed"]:
                    pair[label] = None
                else:
                    saving = 100 * (1 - estimate["MJ_passenger_km"] / ref["MJ_passenger_km"])
                    pair[label] = round(float(saving), 5)
                    counts[body + "_" + label + "_matched"] += 1
                    counts[body + "_" + label + "_5pct"] += int(saving >= 5)
            decisions.append({"case": key, "savings_pct": pair, "extra_failed": penalty["failed"]})
    return {"counts": dict(counts), "decisions": decisions,
            "max_error": {k: float(v) for k, v in errors.items()},
            "max_step_change_kg": float(refinement)}


def campaign(pilot):
    raw = PORTABLE.read_bytes()
    sources = admit(raw)
    stage = "pilot" if pilot else "main"
    probes = denial_probes(sources, raw)
    counts, shaft = shaft_pair(sources, stage)
    jets = audit_airframes(sources["AE-10"], stage)
    return {"summary": {"shaft": counts, "commercial": jets["counts"], "denied": len(probes)},
            "rejections": probes, "shaft_pairs": shaft, "commercial": jets}

def main():
    parser = argparse.ArgumentParser(description=PLAN["hypothesis"])
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("pilot", "capture", "verify"):
        mode.add_argument("--" + name, action="store_true")
    args = parser.parse_args()
    bindings = {str(f.relative_to(REPO)): digest(f) for f in INPUTS}
    data = {"study": PLAN["study"], "version": PLAN["version"], "inputs_sha256": bindings,
            "evidence": PLAN["evidence"], "pilot": campaign(True)}
    if args.pilot:
        print(json.dumps(data["pilot"]["summary"], sort_keys=True))
        return
    data["main"] = campaign(False)
    require(bindings == {str(f.relative_to(REPO)): digest(f) for f in INPUTS}, "inputs changed")
    path = HERE / "result.json"
    payload = encode(data)
    if args.capture:
        with path.open("xb") as file:
            file.write(payload)
    require(path.read_bytes() == payload, "replay differs from first capture")
    print(json.dumps(data["main"]["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
