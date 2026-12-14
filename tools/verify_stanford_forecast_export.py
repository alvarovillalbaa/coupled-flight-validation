"""Reproduce the held-out Stanford forecasts from both artifact owners."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from verify_offset_export import OWNER, WRAPPER, digest, require

ROOT = OWNER.parent
STUDY = OWNER / "successors/stanford-thermal-forecast-v1"
RECEIPT = OWNER / "docs/results/2026/12-03/stanford-thermal-modes-verification.json"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    require(digest(freeze) == freeze_pin, "pinned thermal forecast freeze")
    method = json.loads(freeze.read_bytes())
    pin = method["modal_receipt_sha256"]
    require(digest(RECEIPT) == pin, "verified modal receipt")
    files = {ROOT / p: h for p, h in json.loads(RECEIPT.read_bytes())["files_sha256"].items()}
    files.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    first = STUDY / "results/first-attempt.json"
    files.update({RECEIPT: pin, freeze: freeze_pin, STUDY / "results/study.json": study_pin, first: digest(first)})
    for path in (Path(__file__).resolve(), Path(__file__).with_name("verify_offset_export.py").resolve()):
        files[path] = digest(path)
    owners = {OWNER.name, "storage-density"}
    for path, h in files.items():
        relative = path.relative_to(ROOT)
        require(path.resolve() == path and relative.parts[0] in owners and ".git" not in relative.parts
                and digest(path) == h, "confined verified inputs")
    size = sum(path.stat().st_size for path in files)
    require(size < 2*1024**2, "bounded hardlinked input stage")
    with TemporaryDirectory(prefix="ae06-stanford-forecast-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src, expected in files.items():
            path = stage / src.relative_to(ROOT)
            path.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, path)
            require(digest(path) == expected, "identical source bytes")
        require({p.name for p in stage.iterdir()} == owners and not any(stage.rglob(".git")), "Gitless producer and consumer")

        def verify_action(action):
            entry = str((STUDY / "run_forecast.py").relative_to(ROOT))
            command = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(ROOT), entry, action,
                       "--producer-root", "storage-density", "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(command, cwd=stage, text=True, capture_output=True, timeout=180)
            require(got.returncode == 0, got.stderr)
            command[-3 if action == "replay" else -1] = "0"*64
            bad = subprocess.run(command, cwd=stage, text=True, capture_output=True, timeout=30)
            require(bad.returncode != 0 and "pinned thermal forecast" in bad.stderr, "incorrect pin rejected")
            return got.stdout.strip()

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, independent = pool.map(verify_action, ("replay", "audit"))
    audit = json.loads(independent)
    require(replay == study_pin and audit["status"] == "PASS" and audit["study_sha256"] == study_pin,
            "byte-identical replay and independent exact audit")
    require(not stage.exists() and all(digest(src) == h for src, h in files.items()), "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin,
            "byte_identical_replay": True, "independent_audit": audit, "gitless": True,
            "wrong_pin_controls": {"replay": "freeze", "audit": "study"}, "denial_probes_per_process": 6,
            "staged_owners": sorted(owners), "source_files": len(files), "logical_source_bytes": size,
            "payload_bytes_copied": 0, "temporary_export_removed": True,
            "files_sha256": {str(src.relative_to(ROOT)): h for src, h in files.items()},
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    report = verify(args.freeze_sha256, args.study_sha256, {"replay": args.replay_python, "audit": args.audit_python})
    print(json.dumps(report, sort_keys=True, indent=2))
