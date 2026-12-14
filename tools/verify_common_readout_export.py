"""Replay and independently audit common thermal schedules in a Gitless export."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_offset_export import OWNER, WRAPPER, digest, require

STUDY = OWNER / "successors/thermal-common-readout-v1"
RECEIPT = OWNER / "docs/results/2026/12-02/thermal-polynomial-drift-verification.json"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    require(digest(freeze) == freeze_pin, "pinned common readout freeze")
    method = json.loads(freeze.read_bytes())
    pin = method["predecessor_receipt_sha256"]
    require(digest(RECEIPT) == pin, "pinned polynomial drift receipt")
    files = {OWNER / p:h for p,h in json.loads(RECEIPT.read_bytes())["files_sha256"].items()}
    first = STUDY / "results/first-attempt.json"
    tool = Path(__file__).resolve()
    files.update({RECEIPT:pin, freeze:freeze_pin, STUDY / "results/study.json":study_pin,
                  first:digest(first), tool:digest(tool)})
    files.update({STUDY / n:h for n,h in method["files_sha256"].items()})
    for path, expected in files.items():
        require(path.resolve() == path and path.is_relative_to(OWNER) and ".git" not in path.relative_to(OWNER).parts
                and digest(path) == expected, "confined verified source")
    size = sum(p.stat().st_size for p in files)
    require(size <= 64 * 1024**2, "bounded hardlinked input stage")

    independent, controls = None, {}
    with TemporaryDirectory(prefix="ae06-common-readout-", dir="/private/tmp") as tmp:
        stage = Path(tmp) / OWNER.name
        for src, expected in files.items():
            dst = stage / src.relative_to(OWNER)
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            require(digest(dst) == expected, "same staged source bytes")
        require(not (stage / ".git").exists(), "Gitless staged files")
        entry = str((STUDY / "run_common.py").relative_to(OWNER))
        for action,runtime in runtimes.items():
            cmd = [runtime, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=600)
            require(got.returncode == 0, got.stderr)
            if action == "audit":
                independent = json.loads(got.stdout)
                require(independent["status"] == "PASS" and independent["study_sha256"] == study_pin, "same independent audit")
                cmd[-1] = "0"*64
                controls[action] = "wrong study pin rejected"
            else:
                require(got.stdout.strip() == study_pin, "byte-identical common readout replay")
                cmd[-3] = "0"*64
                controls[action] = "wrong freeze pin rejected"
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            require(bad.returncode != 0 and "pinned" in bad.stderr, "wrong study or freeze hash unexpectedly admitted")
            print(f"Gitless common readout {action} passed", file=sys.stderr, flush=True)
    require(not stage.exists() and all(digest(src) == h for src,h in files.items()), "stage removed and inputs retained")
    return {"status":"PASS", "freeze_sha256":freeze_pin, "study_sha256":study_pin, "byte_identical_replay":True,
            "independent_audit":independent, "wrong_pin_controls":controls, "source_files":len(files),
            "logical_source_bytes":size, "payload_bytes_copied":0, "gitless":True, "temporary_export_removed":True,
            "denial_probes_per_process":6, "files_sha256":{str(src.relative_to(OWNER)):h for src,h in files.items()},
            "runtimes":{k:subprocess.check_output([p,"--version"],text=True).strip() for k,p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay":args.replay_python, "audit":args.audit_python}), sort_keys=True, indent=2))
