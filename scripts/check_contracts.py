"""Run the existing FND-01 validator read-only; never install its dependencies."""

import argparse
from copy import deepcopy
import json
from pathlib import Path
import sys
from common import ROOT,read
from coupled_flight.evidence import import_artifact


def check(repo):
    sys.path.insert(0,str(repo.resolve()/"src"))
    from research_contracts import validate, validate_bundle
    count = 0
    for path in sorted((ROOT/"results/contracts").glob("*.json")):
        if path.name == "bundle.json": continue
        kind = "artifact" if path.name.endswith(".artifact.json") else "result" if path.name.endswith(".result.json") else path.stem
        errors = validate(json.loads(path.read_text()),kind,root=ROOT)
        if errors: raise ValueError((path.name,errors))
        count += 1
    bundle = read("results/contracts/bundle.json")
    errors = validate_bundle(bundle,root=ROOT)
    if errors: raise ValueError(errors)
    for name in ("model","graph","scenario"):
        import_artifact(ROOT,read(f"results/contracts/{name}.artifact.json"))
    artifact = read("results/contracts/model.artifact.json")
    bad = deepcopy(artifact);bad["payload_sha256"] = "0"*64
    assert validate(bad,"artifact",root=ROOT)
    bad = deepcopy(artifact);bad["payload_path"] = "../escape.json"
    assert validate(bad,"artifact",root=ROOT)
    bad = deepcopy(bundle);bad["result"]["arm_id"] = "unknown"
    assert validate_bundle(bad,root=ROOT)
    return {"envelopes":count,"linked_bundle":"PASS","typed_domain_imports":3,"tamper_rejections":3,"fresh_installation":False}


if __name__ == "__main__":
    p = argparse.ArgumentParser();p.add_argument("--contracts-repo",type=Path,required=True)
    print(json.dumps(check(p.parse_args().contracts_repo),indent=2))
