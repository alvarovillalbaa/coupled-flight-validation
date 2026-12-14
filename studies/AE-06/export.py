"""Read only pinned JSON artifacts, without importing either producer."""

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



def project(root, study, pin):
    repo = root / pin["repo"]
    study_path = Path("studies") / study
    payload = (repo / study_path / "result.json").read_bytes()
    require(sha256(payload).hexdigest() == pin["sha256"], "producer result digest")
    result = json.loads(payload)
    require(result["study"] == study and result["version"] == pin["version"], "producer identity")

    def read(rel):
        raw = (repo / rel).read_bytes()
        expected = result["inputs_sha256"][str(rel)]
        require(sha256(raw).hexdigest() == expected, "producer input digest")
        return json.loads(raw)

    plan = read(study_path / "protocol.json")
    require((plan["study"], plan["version"]) == (study, pin["version"]), "protocol identity")
    export = {"sha256": pin["sha256"], "study": study, "version": pin["version"]}
    if study == "AE-10":
        fields = ("geometry", "technology", "scenarios", "mass_limit_kg", "installed_storage_m3",
                  "gate_limit_m", "passengers", "kg_per_passenger", "reserve_km", "climb_m",
                  "pilot_routes_km", "main_routes_km")
        export["reference"] = {k: plan[k] for k in fields}
        export["boundary"] = "thrust_work"
        for stage in ("pilot", "main"):
            export[stage] = [{k: v for k, v in r.items() if k not in
                              ("ld", "dry_kg", "gate_span_m", "iterations", "reserve_MJ")}
                             for r in result[stage]["rows"]]
        return export

    export["boundary"] = "shaft_work"
    export["reference"] = {}
    power_cap = read("component_cards/conventional.json")["ratings"]["maximum_W"]
    for chain in plan["chains"]:
        card = read(f"component_cards/{chain}.json")
        require(power_cap == card["ratings"]["maximum_W"], "inconsistent power scale")
    for family, dry in plan["airframe_excluding_payload_and_system_kg"].items():
        profile = read(f"reference_missions/{family}.json")
        export["reference"][family] = dict(fixed_kg=dry + profile["payload_kg"],
                                           system_kg=profile["system_mass_limit_kg"],
                                           system_m3=profile["system_volume_limit_m3"],
                                           max_W=power_cap,
                                           peak_W=max(max(s["shaft_W"]) for s in profile["segments"]))
    for stage in ("pilot", "main"):
        export[stage] = []
        for m in result[stage]["missions"]:
            arms = {}
            for name in pin["labels"]:
                row = m["results"][name]
                arms[name] = {k: row[k] for k in ("prescribed_kg", "prescribed_status", "status",
                                                  "constraints", "installed_kg", "installed_m3") if k in row}
            export[stage].append(dict(km=m["km"], family=m["family"], offset_K=m["offset_K"],
                                      arms=arms))
    return export


def build(root):
    return {key: project(root, key, pin) for key, pin in PLAN["producers"].items()}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-root", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    path = HERE / "portable.json"
    data = encode(build(args.source_root))
    if args.capture:
        with path.open("xb") as file:
            file.write(data)
    require(path.read_bytes() == data, "portable projection mismatch")
    print("Three matched producer exports", digest(path))
