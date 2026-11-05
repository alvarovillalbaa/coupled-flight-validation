"""Independent analytic fixtures, Decimal ledgers, coverage and domain gates."""

from collections import Counter
from decimal import Decimal, localcontext
import json
import math
from common import ROOT, read, write, check_freeze
from coupled_flight.contracts import graph, ned_to_enu, validate_scenario
from coupled_flight.model import rhs, battery, rk4_step, ARMS
from study import FAMILIES


def analytic():
    p = read("model_cards/electric-vertical-v1.json")["parameters"]
    delivered, amps, loss, ocv = battery(3000,.9,295,p,1)
    electrical = abs(ocv*amps - delivered - loss)/3000
    # Constant command with unconstrained supply: exact relaxation solution.
    y = [0.,0.,.9,295.,295.] + [0.]*7
    force = {"ambient_K":295., "resistance_scale":1., "derate":1., "gust":0.}
    for _ in range(600):
        y = rk4_step(y,.1,lambda state: rhs(state,1,force,p,"coupled"))
    z_exact = 60-p["motion_tau_s"]*(1-math.exp(-60/p["motion_tau_s"]))
    motion = abs(y[0]-z_exact)/z_exact
    # Isolated RC exact benchmark uses the production RK4 stepper.
    temperature = [300.]
    for _ in range(600):
        temperature = rk4_step(temperature,.1,lambda state: [(100-5*(state[0]-295))/1800])
    exact = 315+(300-315)*math.exp(-5*60/1800)
    rc = abs(temperature[0]-exact)/exact
    assert max(electrical,motion,rc) < .001
    assert ned_to_enu(ned_to_enu([1,2,3])) == [1,2,3]
    return {"electrical_balance_relative":electrical,"motion_exact_relative":motion,"RC_exact_relative":rc,
        "maximum_relative_error":max(electrical,motion,rc),"threshold":.001,"frame_roundtrip":"PASS", "mass_balance":"fixed mass, no mass flow"}


def verify(stage):
    check_freeze(stage)
    scenarios = read(f"scenario_library/{stage}.json")
    result = read(f"results/{stage}/study.json.gz")
    dossier = read(f"reports/{stage}/dossier.json")
    for s in scenarios: validate_scenario(s)
    expected = {(s["scenario_id"],arm) for s in scenarios for arm in ARMS}
    keys = [(r["scenario_id"],r["arm"]) for r in result["rows"]]
    assert len(keys) == len(set(keys)) == len(expected) and set(keys) == expected
    assert {s["family"] for s in scenarios} == set(FAMILIES)
    assert len({s["scenario_id"] for s in scenarios}) == len(scenarios)
    assert dossier["counts"]["scheduled"] == len(expected)
    assert dossier["counts"]["attempted"] == dossier["counts"]["valid"]+dossier["counts"]["failed"]
    assert dossier["counts"]["scheduled"] == dossier["counts"]["attempted"]+dossier["counts"]["unattempted"]
    assert dossier["primary_refinement_gate"] and dossier["cross_code_gate"]
    p = read("model_cards/electric-vertical-v1.json")["parameters"]
    D = lambda x: Decimal(str(x))
    maximum = 0.; count = 0
    with localcontext() as ctx:
        ctx.prec = 40
        for r in result["rows"]:
            if r["status"] != "valid": continue
            base = r["base"]
            assert math.isfinite(base["energy_J"]) and base["final"]["soc"] > 0
            for t in base["trace"]:
                a,b = t["initial"],t["state"]
                delta = lambda key: D(b[key])-D(a[key])
                chemical = delta("chemical_J")
                residuals = [chemical-delta("terminal_J")-delta("ohmic_J"), delta("terminal_J")-delta("shaft_J")-delta("motor_heat_J"),
                    D(p["capacity_C"])*delta("soc")+delta("charge_C")]
                heat_stored = D(p["heat_capacity_J_K"])*(D(".6")*delta("core_K")+D(".4")*delta("surface_K")) if r["arm"] == "two_node" else D(p["heat_capacity_J_K"])*delta("core_K")
                residuals.append(heat_stored-delta("ohmic_J")-D(p["motor_heat_fraction"])*delta("motor_heat_J")+delta("rejected_J"))
                maximum = max(maximum,max(float(abs(x)/max(D(1),abs(chemical))) for x in residuals))
                assert t["observation_time_s"] <= t["time_s"]-.5+1e-8
                count += 1
    assert maximum < 1e-9, maximum
    return {"scenarios":len(scenarios),"slots":len(expected),"independent_world_blocks":dossier["independent_world_blocks"],
        "Decimal_intervals":count,"maximum_normalized_balance_residual":maximum,"dispositions":dict(Counter(d["disposition"] for d in dossier["dossiers"])),
        "physical_validation":False,"maximum_primary_refinement_relative":dossier["maximum_primary_refinement_relative"],
        "maximum_cross_code_energy_relative":dossier["maximum_cross_code_energy_relative"]}


def check():
    assert not {s["world"] for s in read("scenario_library/pilot.json")}&{s["world"] for s in read("scenario_library/main.json")}
    from common import sha
    for path,digest in read("docs/sources/zip-digests.json").items(): assert sha(path) == digest
    return {"analytic":analytic(),"pilot":verify("pilot"),"main":verify("main"),"pilot_main_disjoint":True,"physical_validation":False}


if __name__ == "__main__":
    if (ROOT/"experiments/main-freeze.json").exists(): print(json.dumps(check(),indent=2))
    else: print(json.dumps(analytic(),indent=2))
