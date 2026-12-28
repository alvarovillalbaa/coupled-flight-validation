"""Run the frozen pure-command-delay sensitivity on the existing model."""

import argparse
from bisect import bisect_right
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path
import struct
import sys

from transport import DelayedCommand

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
FREEZE = HERE/"freeze.json"
OUT = HERE/"results"
PARENT = "experiments/main-freeze.json"
NATIVE = "results/main/study.json.gz"
RECEIPT = "docs/results/2026/11-05/verification.json"
sys.path.insert(0,str(OWNER/"src"))
from coupled_flight.contracts import require, validate_graph, validate_scenario
from coupled_flight.evidence import validate_model
from coupled_flight.model import FIELDS, rhs, rk4_step
from coupled_flight.reference import derivative, trapezoid


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def encode(value):
    return (json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()


def claim(path,value):
    with path.open("xb") as writer:
        writer.write(encode(value))


def bind():
    plan=load(HERE/"protocol.json")
    require(all(digest(OWNER/p)==plan[k] for p,k in ((PARENT,"main_freeze_sha256"),(NATIVE,"main_result_sha256"),
                                                     (RECEIPT,"native_verification_sha256"))), "pinned native cases and checks")
    source=load(OWNER/PARENT)["files"]
    require(all(digest(OWNER/p)==h for p,h in source.items()), "verified native source manifest")
    graph=load(OWNER/"examples/graph.json")
    validate_graph(graph)
    require(all(e["sample_s"]==plan["controller_sample_s"]==0.5 for e in graph["edges"]), "same native command clock")
    card=load(OWNER/"model_cards/electric-vertical-v1.json")
    validate_model(card)
    cases=load(OWNER/"scenario_library/main.json")
    for s in cases:
        validate_scenario(s)
    native=json.loads(gzip.decompress((OWNER/NATIVE).read_bytes()))
    comparator={r["scenario_id"]:r["cross_code"] for r in native["references"]}
    proof=load(OWNER/RECEIPT)["checks"]["main"]
    require(len(cases)==len(comparator)==proof["scenarios"]==plan["scenarios"] and
            set(comparator)=={s["scenario_id"] for s in cases}, "full paired main roster")
    files=("protocol.json","README.md","run_delay.py","transport.py","audit_delay.py","tests/test_transport.py")
    method={"study":plan["study"],"parent_files_sha256":source | {p:digest(OWNER/p) for p in (PARENT,NATIVE,RECEIPT)},
            "files_sha256":{p:digest(HERE/p) for p in files}}
    return plan,card["parameters"],cases,comparator,method


def variants(plan):
    yield 0,"fifo"
    for lag in plan["transport_delay_s"][1:]:
        for policy in plan["positive_delay_policies"]:
            yield lag,policy


def simulate(s,card,lag,policy,dt,transport=DelayedCommand,reference=False):
    initial=s["initial"]
    y=[initial["z_m"],initial["vz_m_s"],initial["soc"],initial["temperature_K"],initial["temperature_K"]]+[0.]*7
    active=transport(lag,policy=="local_neutral")
    observations=[y[0]]
    timestamps=[0.]
    forcing={"ambient_K":s["ambient_K"],"resistance_scale":s["resistance_scale"],"derate":1.,"gust":0.}
    target_i=fault_i=0
    delay=bias=last_observation=estimate=0.
    fallback=dropout=False
    next_tick=0.
    tracking=fallback_exposure=0.
    peak=y[3]
    stale_ticks=fallback_ticks=violation_count=0
    stop="duration"
    tape=sha256()
    stepper=trapezoid if reference else rk4_step
    pack=struct.Struct("!dd?")
    for i in range(round(s["duration_s"]/dt)):
        t=i*dt
        while target_i+1<len(s["targets"]) and s["targets"][target_i+1]["time_s"]<=t:
            target_i+=1
        target=s["targets"][target_i]["altitude_m"]
        while fault_i<len(s["faults"]) and s["faults"][fault_i]["time_s"]<=t:
            event=s["faults"][fault_i]
            kind,value=event["type"],event["value"]
            if kind in ("derate","gust"):
                forcing[kind]=value
            elif kind=="delay":
                delay=value
            elif kind=="sensor_dropout":
                dropout=bool(value)
            elif kind=="sensor_bias":
                bias=value
            else:
                raise ArithmeticError("scheduled solver failure")
            fault_i+=1
        command=None
        if t>=next_tick:
            jitter=s["jitter_s"][min(int(t),len(s["jitter_s"])-1)]
            j=bisect_right(timestamps,t-delay-abs(jitter)+1e-9)-1
            if not dropout and j>=0:
                estimate=observations[j]+bias
                last_observation=timestamps[j]
            age=t-last_observation
            stale_ticks+=int(age>0.5)
            fallback=age>2
            fallback_ticks+=int(fallback)
            desired=0. if fallback else max(-1.,min(3.,.12*(target-estimate)))
            command=(desired,fallback)
            next_tick=t+(1. if jitter>.04 else .5)
        applied=active.at(t,command)
        tape.update(pack.pack(t,applied,fallback))
        fallback_exposure+=abs(applied)*dt if fallback else 0.
        if reference:
            y=stepper(y,dt,lambda state:derivative(state,applied,forcing,card))
        else:
            y=stepper(y,dt,lambda state:rhs(state,applied,forcing,card,"coupled"))
        require(all(math.isfinite(v) for v in y),"finite numerical states")
        peak=max(peak,y[3])
        tracking+=dt*(y[0]-target)**2
        violation_count+=int(y[3]>s["stop"]["temperature_limit_K"])
        timestamps.append(t+dt)
        observations.append(y[0])
        if y[2]<=s["stop"]["minimum_soc"]:
            stop="depleted"
            break
        if abs(y[0])>1000 or abs(y[1])>100:
            stop="domain_exit"
            break
    elapsed=(i+1)*dt
    return {"final":dict(zip(FIELDS,y)),"elapsed_s":elapsed,"stop_reason":stop,"energy_J":y[5],
            "tracking_rmse_m":math.sqrt(tracking/elapsed),"peak_temperature_K":peak,"limit_exceedance_s":violation_count*dt,
            "completion":stop=="duration" and abs(y[0]-target)<=10 and not violation_count,
            "stale_ticks":stale_ticks,"fallback_ticks":fallback_ticks,"applied_tape_sha256":tape.hexdigest(),
            "fallback_non_neutral_request_integral_m":fallback_exposure}


NATIVE_FIELDS=("final","elapsed_s","stop_reason","energy_J","tracking_rmse_m","peak_temperature_K",
               "limit_exceedance_s","completion","stale_ticks","fallback_ticks")


def evaluate(plan,card,cases,comparator,mark):
    rows=[]
    counts={"scheduled":0,"valid":0,"failed":0,"native_zero_comparisons_passed":0}
    for s in cases:
        role=[]
        for lag,policy in variants(plan):
            record={"delay_s":lag,"policy":policy,"runs":[]}
            for step in plan["physics_step_s"]:
                counts["scheduled"]+=1
                try:
                    value=simulate(s,card,lag,policy,step)
                except (ArithmeticError,ValueError) as exc:
                    counts["failed"]+=1
                    record["runs"].append({"step_s":step,"status":"failed","reason":f"{type(exc).__name__}: {exc}"})
                    continue
                if lag==0 and step==plan["cross_code_step_s"]:
                    native=comparator[s["scenario_id"]]
                    require(all(native[k]==value[k] for k in NATIVE_FIELDS),"zero-delay run matches native RK4 exactly")
                    counts["native_zero_comparisons_passed"]+=1
                counts["valid"]+=1
                record["runs"].append({"step_s":step,"status":"valid",**value})
            role.append(record)
        rows.append({"scenario_id":s["scenario_id"],"family":s["family"],"world":s["world"],"arms":role})
    return mark | {"counts":counts,"rows":rows}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action",choices=("seal","capture","replay","audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args=cli.parse_args()
    plan,card,cases,comparator,method=bind()
    if args.action=="seal":
        require(not OUT.exists(),"fresh command-delay study")
        claim(FREEZE,method)
        print(digest(FREEZE))
        return
    require(load(FREEZE)==method and digest(FREEZE)==args.freeze_sha256,"pinned command-delay method")
    mark={"study":plan["study"],"freeze_sha256":args.freeze_sha256}
    first,study=OUT/"first-attempt.json",OUT/"study.json.gz"
    if args.action=="capture":
        OUT.mkdir()
        claim(first,mark)
    else:
        require(load(first)==mark and digest(study)==args.study_sha256,"pinned first command-delay outcome")
    if args.action=="audit":
        from audit_delay import audit
        saved=json.loads(gzip.decompress(study.read_bytes()))
        print(encode(audit(plan,card,cases,comparator,mark,saved)|{"study_sha256":args.study_sha256}).decode(),end="")
        return
    value=evaluate(plan,card,cases,comparator,mark)
    encoded=encode(value)
    if args.action=="capture":
        with study.open("xb") as writer:
            writer.write(gzip.compress(encoded,mtime=0))
    else:
        require(gzip.decompress(study.read_bytes())==encoded,"byte-identical uncompressed command-delay result")
    print(digest(study))


if __name__=="__main__":
    main()
