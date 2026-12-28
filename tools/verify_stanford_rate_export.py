"""Verify affine early-temperature forecasts in a read-only Gitless stage."""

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
STUDY = OWNER / "successors/stanford-thermal-rate-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    result = STUDY / "results/study.json"
    first = result.with_name("first-attempt.json")
    require(digest(freeze) == freeze_pin and digest(result) == study_pin, "pinned thermal rate inputs")
    method = json.loads(freeze.read_bytes())
    paths = {ROOT / p: h for p, h in method["source_sha256"].items()}
    paths.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    paths.update({freeze: freeze_pin, result: study_pin, first: digest(first)})
    here = Path(__file__).resolve()
    paths.update({p: digest(p) for p in (here, here.with_name("verify_offset_export.py"))})
    size = sum(path.stat().st_size for path in paths)
    require(size < 16 * 1024**2, "bounded hardlinked input stage")
    owners = {OWNER.name, "storage-density"}
    entry = str((STUDY / "run_rate.py").relative_to(ROOT))
    with TemporaryDirectory(prefix="ae06-stanford-rate-verify-", dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src, expected in paths.items():
            path = src.relative_to(ROOT)
            require(src.resolve() == src and path.parts[0] in owners and ".git" not in path.parts
                    and digest(src) == expected, "confined verified inputs")
            require(path.parts[0] == OWNER.name or path.suffix == ".json", "only pinned storage JSON")
            dest = stage / path
            dest.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dest)
            require(digest(dest) == expected, "identical staged source")
        require({p.name for p in stage.iterdir()} == owners and not any(stage.rglob(".git")), "Gitless producer and consumer")

        def invoke(action, requested_freeze=freeze_pin, requested_study=study_pin):
            command = [runtimes[action], "-I", "-S", "-B", "-c", WRAPPER, str(ROOT), entry, action,
                       "--producer-root", "storage-density", "--freeze-sha256", requested_freeze,
                       "--study-sha256", requested_study]
            return subprocess.run(command, cwd=stage, text=True, capture_output=True, timeout=120)

        def verify_action(action):
            good = invoke(action)
            require(good.returncode == 0, good.stderr)
            wrong = "0" * 64
            bad = invoke(action, requested_freeze=wrong) if action == "replay" else invoke(action, requested_study=wrong)
            require(bad.returncode != 0 and "pinned thermal rate" in bad.stderr, "incorrect pin refused")
            return good.stdout.strip()

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, independent = pool.map(verify_action, ("replay", "audit"))
        dst = stage / result.relative_to(ROOT)
        changed = json.loads(dst.read_bytes())
        row = next(iter(changed["rows"].values()))
        row["arms"]["matched"]["variants"]["four_read_ols/fit_1/20"]["factors"][0] = "-1"
        dst.unlink()
        dst.write_text(json.dumps(changed), encoding="utf-8")
        bad = invoke("audit", requested_study=digest(dst))
        require(bad.returncode != 0 and "exact smallest minimizing slope coefficient" in bad.stderr,
                "independent audit refused a rehashed invalid slope")

    audit = json.loads(independent)
    require(replay == study_pin and audit["status"] == "PASS" and audit["study_sha256"] == study_pin,
            "exact replay and independently checked forecast intervals")
    require(not stage.exists() and all(digest(src) == h for src, h in paths.items()), "stage removed and inputs retained")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin, "byte_identical_replay": True,
            "independent_audit": audit, "gitless": True, "producer_json_only": True, "source_files": len(paths),
            "logical_source_bytes": size, "payload_bytes_copied": 0, "temporary_export_removed": True,
            "wrong_pin_controls": {"replay": "freeze", "audit": "study"}, "denial_probes_per_process": 6,
            "rehashed_invalid_slope_rejected": True,
            "files_sha256": {str(src.relative_to(ROOT)): h for src, h in paths.items()},
            "runtimes": {k: subprocess.check_output([p, "--version"], text=True).strip() for k, p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256", required=True)
    cli.add_argument("--study-sha256", required=True)
    cli.add_argument("--replay-python", required=True)
    cli.add_argument("--audit-python", default=sys.executable)
    args = cli.parse_args()
    proof = verify(args.freeze_sha256, args.study_sha256, {"replay": args.replay_python, "audit": args.audit_python})
    print(json.dumps(proof, sort_keys=True, indent=2))
