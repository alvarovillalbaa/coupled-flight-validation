"""Verify exact condition transfer with only pinned storage JSON in a Gitless stage."""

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
STUDY = OWNER / "successors/stanford-thermal-transfer-v1"


def verify(freeze_pin, study_pin, runtimes):
    freeze = STUDY / "freeze.json"
    require(digest(freeze) == freeze_pin, "pinned thermal transfer method")
    method = json.loads(freeze.read_bytes())
    paths = {ROOT / p: h for p,h in method["source_sha256"].items()}
    paths.update({STUDY / n:h for n,h in method["files_sha256"].items()})
    first = STUDY / "results/first-attempt.json"
    paths.update({freeze:freeze_pin, STUDY/"results/study.json":study_pin, first:digest(first)})
    here = Path(__file__).resolve()
    for path in (here,here.with_name("verify_offset_export.py")):
        paths[path] = digest(path)
    size = sum(path.stat().st_size for path in paths)
    require(size < 8*1024**2, "bounded hardlinked input stage")
    owners = {OWNER.name,"storage-density"}
    with TemporaryDirectory(prefix="ae06-stanford-transfer-",dir="/private/tmp") as tmp:
        stage = Path(tmp)
        for src,expected in paths.items():
            path = src.relative_to(ROOT)
            require(src.resolve() == src and path.parts[0] in owners and ".git" not in path.parts
                    and digest(src) == expected, "confined verified inputs")
            require(path.parts[0] == OWNER.name or path.suffix == ".json", "only producer JSON imported")
            dst = stage/path
            dst.parent.mkdir(parents=True,exist_ok=True)
            os.link(src,dst)
            require(digest(dst) == expected, "identical source bytes")
        require({p.name for p in stage.iterdir()} == owners and not any(stage.rglob(".git")), "Gitless producer and consumer")

        def verify_action(action):
            entry = str((STUDY/"run_transfer.py").relative_to(ROOT))
            command = [runtimes[action],"-I","-S","-B","-c",WRAPPER,str(ROOT),entry,action,
                       "--producer-root","storage-density","--freeze-sha256",freeze_pin,"--study-sha256",study_pin]
            got = subprocess.run(command,cwd=stage,text=True,capture_output=True,timeout=420)
            require(got.returncode == 0,got.stderr)
            command[-3 if action == "replay" else -1] = "0"*64
            bad = subprocess.run(command,cwd=stage,text=True,capture_output=True,timeout=30)
            require(bad.returncode != 0 and "pinned thermal transfer" in bad.stderr,"incorrect pin rejected")
            return got.stdout.strip()

        with ThreadPoolExecutor(max_workers=2) as pool:
            replay, independent = pool.map(verify_action,("replay","audit"))
    audit = json.loads(independent)
    require(replay == study_pin and audit["status"] == "PASS" and audit["study_sha256"] == study_pin,
            "byte-identical replay and independent exact audit")
    require(not stage.exists() and all(digest(src) == h for src,h in paths.items()), "stage removed and inputs retained")
    return {"status":"PASS","freeze_sha256":freeze_pin,"study_sha256":study_pin,"byte_identical_replay":True,
            "independent_audit":audit,"gitless":True,"producer_json_only":True,
            "wrong_pin_controls":{"replay":"freeze","audit":"study"},"denial_probes_per_process":6,
            "staged_owners":sorted(owners),"source_files":len(paths),"logical_source_bytes":size,
            "payload_bytes_copied":0,"temporary_export_removed":True,
            "files_sha256":{str(p.relative_to(ROOT)):h for p,h in paths.items()},
            "runtimes":{k:subprocess.check_output([p,"--version"],text=True).strip() for k,p in runtimes.items()}}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--freeze-sha256",required=True)
    cli.add_argument("--study-sha256",required=True)
    cli.add_argument("--replay-python",required=True)
    cli.add_argument("--audit-python",default=sys.executable)
    args = cli.parse_args()
    result = verify(args.freeze_sha256,args.study_sha256,{"replay":args.replay_python,"audit":args.audit_python})
    print(json.dumps(result,sort_keys=True,indent=2))
