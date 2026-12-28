"""Replay and audit frozen reversed heat trials in an isolated Gitless export."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_offset_export import OWNER, WRAPPER, digest, require

STUDY = OWNER / "successors/thermal-reversed-readout-v1"
PARENT = OWNER / "docs/results/2026/12-02/thermal-common-readout-verification.json"


def manifest(freeze_pin, study_pin):
    freeze = STUDY / "freeze.json"
    require(digest(freeze) == freeze_pin, "pinned thermal reversal freeze")
    method = json.loads(freeze.read_bytes())
    parent_pin = method["parent_receipt_sha256"]
    require(digest(PARENT) == parent_pin, "pinned common readout receipt")
    files = {OWNER / path: value for path, value in json.loads(PARENT.read_bytes())["files_sha256"].items()}
    first = STUDY / "results/first-attempt.json"
    verifier = Path(__file__).resolve()
    files.update({PARENT: parent_pin, freeze: freeze_pin, STUDY / "results/study.json": study_pin,
                  first: digest(first), verifier: digest(verifier)})
    files.update({STUDY / name: value for name, value in method["files_sha256"].items()})
    for path, expected in files.items():
        require(path.resolve() == path and path.is_relative_to(OWNER)
                and ".git" not in path.relative_to(OWNER).parts
                and digest(path) == expected, "confined pinned input")
    return files


def check(stage, action, runtime, freeze_pin, study_pin):
    entry = (STUDY / "run_thermal_reversal.py").relative_to(OWNER)
    cmd = [runtime, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), str(entry), action,
           "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
    output = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=900)
    require(output.returncode == 0, output.stderr)
    if action == "audit":
        audit = json.loads(output.stdout)
        require(audit["status"] == "PASS" and audit["study_sha256"] == study_pin, "pinned independent audit")
        cmd[-1] = "0" * 64
        control = "wrong study pin rejected"
    else:
        audit = None
        require(output.stdout.strip() == study_pin, "byte-identical reversed trial replay")
        cmd[-3] = "0" * 64
        control = "wrong freeze pin rejected"
    bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
    require(bad.returncode != 0 and "pinned" in bad.stderr, "wrong hash unexpectedly admitted")
    print(f"Gitless thermal reversal {action} passed", file=sys.stderr, flush=True)
    return audit, control


def verify(freeze_pin, study_pin, runtimes):
    files = manifest(freeze_pin, study_pin)
    size = sum(path.stat().st_size for path in files)
    require(size <= 64 * 1024**2, "bounded input stage")
    with TemporaryDirectory(prefix="ae06-thermal-reversal-", dir="/private/tmp") as tmp:
        stage = Path(tmp) / OWNER.name
        for src, expected in files.items():
            dst = stage / src.relative_to(OWNER)
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            require(digest(dst) == expected, "same staged source bytes")
        require(not (stage / ".git").exists(), "Gitless staged files")
        with ThreadPoolExecutor(max_workers=2) as pool:
            tasks = {action: pool.submit(check, stage, action, runtime, freeze_pin, study_pin)
                     for action, runtime in runtimes.items()}
            outcomes = {action: task.result() for action, task in tasks.items()}
    require(not stage.exists() and all(digest(src) == value for src, value in files.items()),
            "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin,
            "byte_identical_replay": True, "independent_audit": outcomes["audit"][0],
            "wrong_pin_controls": {action: outcome[1] for action, outcome in outcomes.items()},
            "source_files": len(files), "logical_source_bytes": size, "payload_bytes_copied": 0,
            "gitless": True, "temporary_export_removed": True, "denial_probes_per_process": 6,
            "files_sha256": {str(src.relative_to(OWNER)): value for src, value in files.items()},
            "runtimes": {action: subprocess.check_output([runtime, "--version"], text=True).strip()
                         for action, runtime in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
