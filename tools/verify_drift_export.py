"""Replay and independently audit affine-drift evidence in a Gitless export."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_offset_export import OWNER, WRAPPER, digest, require

STUDY = OWNER / "successors/thermal-affine-drift-v1"
RECEIPT = OWNER / "docs/results/2026/12-02/thermal-offset-cancellation-verification.json"


def paths_for(freeze_pin, study_pin):
    freeze = STUDY / "freeze.json"
    require(digest(freeze) == freeze_pin, "pinned affine-drift freeze")
    method = json.loads(freeze.read_text())
    require(digest(RECEIPT) == method["offset_receipt_sha256"], "pinned offset receipt")
    files = {OWNER / p: h for p, h in json.loads(RECEIPT.read_text())["files_sha256"].items()}
    first = STUDY / "results/first-attempt.json"
    files.update({RECEIPT: method["offset_receipt_sha256"], freeze: freeze_pin,
                  STUDY / "results/study.json": study_pin, first: digest(first)})
    files.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    tool = Path(__file__).resolve()
    files[tool] = digest(tool)
    return files


def verify(freeze_pin, study_pin, runtimes):
    files = paths_for(freeze_pin, study_pin)
    size = sum(p.stat().st_size for p in files)
    require(size <= 64 * 1024**2, "bounded hardlinked input stage")
    with TemporaryDirectory(prefix="ae06-drift-", dir="/private/tmp") as tmp:
        stage = Path(tmp) / OWNER.name
        for src, expected in files.items():
            require(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == expected, "confined verified source")
            dst = stage / src.relative_to(OWNER)
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            require(digest(dst) == expected, "same staged source bytes")
        require(not (stage / ".git").exists(), "Gitless staged files")
        audit, negatives = None, {}
        entry = str((STUDY / "run_drift.py").relative_to(OWNER))
        for action, runtime in runtimes.items():
            cmd = [runtime, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), entry, action,
                   "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=600)
            require(got.returncode == 0, got.stderr)
            if action == "audit":
                audit = json.loads(got.stdout)
                require(audit["status"] == "PASS" and audit["study_sha256"] == study_pin, "same independent audit")
                cmd[-1] = "0" * 64
                negatives[action] = "wrong study pin rejected"
            else:
                require(got.stdout.strip() == study_pin, "byte-identical drift replay")
                cmd[-3] = "0" * 64
                negatives[action] = "wrong freeze pin rejected"
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=30)
            require(bad.returncode != 0 and "pinned" in bad.stderr, "wrong hash unexpectedly admitted")
            print(f"Gitless affine-drift {action} passed", file=sys.stderr, flush=True)
    require(not Path(tmp).exists() and all(digest(src) == pin for src, pin in files.items()), "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "byte_identical_replay": True,
            "independent_audit": audit, "wrong_pin_controls": negatives,
            "files_sha256": {str(src.relative_to(OWNER)): h for src, h in files.items()},
            "source_files": len(files), "logical_source_bytes": size, "payload_bytes_copied": 0,
            "gitless": True, "temporary_export_removed": True, "denial_probes_per_process": 6,
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    print(json.dumps(verify(args.freeze_sha256, args.study_sha256,
                            {"replay": args.replay_python, "audit": args.audit_python}), sort_keys=True, indent=2))
