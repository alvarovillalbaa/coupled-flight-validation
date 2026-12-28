"""Verify early-reading uncertainty with the pinned producer JSON only."""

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
STUDY = OWNER/"successors/stanford-thermal-prefix-error-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY/"freeze.json"
    require(digest(freeze) == freeze_pin, "pinned thermal prefix-error method")
    method = json.loads(freeze.read_bytes())
    paths = {ROOT/p:h for p,h in method["source_sha256"].items()}
    paths.update({STUDY/n:h for n,h in method["files_sha256"].items()})
    first = STUDY/"results/first-attempt.json"
    paths.update({freeze:freeze_pin,STUDY/"results/study.json":study_pin,first:digest(first)})
    here = Path(__file__).resolve()
    for path in (here,here.with_name("verify_offset_export.py")):
        paths[path] = digest(path)
    size = sum(path.stat().st_size for path in paths)
    require(size < 16*1024**2, "bounded hardlinked input stage")
    owners = {OWNER.name,"storage-density"}
    with TemporaryDirectory(prefix="ae06-stanford-prefix-error-",dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src,expected in paths.items():
            path = src.relative_to(ROOT)
            require(src.resolve() == src and path.parts[0] in owners and ".git" not in path.parts
                    and digest(src) == expected, "confined verified inputs")
            require(path.parts[0] == OWNER.name or path.suffix == ".json", "only pinned storage JSON")
            dest = stage/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            os.link(src,dest)
            require(digest(dest) == expected, "identical staged source")
        require({p.name for p in stage.iterdir()} == owners and not any(stage.rglob(".git")), "Gitless producer and consumer")

        def verify_action(action):
            entry = str((STUDY/"run_prefix_error.py").relative_to(ROOT))
            command = [runtimes[action],"-I","-S","-B","-c",WRAPPER,str(ROOT),entry,action,
                       "--producer-root","storage-density","--freeze-sha256",freeze_pin,"--study-sha256",study_pin]
            got = subprocess.run(command,cwd=stage,text=True,capture_output=True,timeout=420)
            require(got.returncode == 0,got.stderr)
            command[-3 if action == "replay" else -1] = "0" * 64
            bad = subprocess.run(command,cwd=stage,text=True,capture_output=True,timeout=30)
            require(bad.returncode != 0 and "pinned thermal prefix-error" in bad.stderr,"incorrect pin refused")
            return got.stdout.strip()

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, independent = pool.map(verify_action,("replay","audit"))
    audit = json.loads(independent)
    require(replay == study_pin and audit["status"] == "PASS" and audit["study_sha256"] == study_pin,
            "exact replay and independently checked forecast intervals")
    require(not stage.exists() and all(digest(src) == h for src,h in paths.items()), "stage removed and inputs retained")
    return {"status":"PASS","freeze_sha256":freeze_pin,"study_sha256":study_pin,"byte_identical_replay":True,
            "independent_audit":audit,"gitless":True,"producer_json_only":True,"source_files":len(paths),
            "logical_source_bytes":size,"payload_bytes_copied":0,"temporary_export_removed":True,
            "wrong_pin_controls":{"replay":"freeze","audit":"study"},"denial_probes_per_process":6,
            "files_sha256":{str(src.relative_to(ROOT)):h for src,h in paths.items()},
            "runtimes":{k:subprocess.check_output([p,"--version"],text=True).strip() for k,p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    cli.add_argument("--replay-python",required=True)
    cli.add_argument("--audit-python",default=sys.executable)
    args = cli.parse_args()
    proof = verify(args.freeze_sha256,args.study_sha256,{"replay":args.replay_python,"audit":args.audit_python})
    print(json.dumps(proof,sort_keys=True,indent=2))
