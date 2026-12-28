"""Verify the frozen sensor-offset study in a read-only Gitless export."""

import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

OWNER = Path(__file__).resolve().parents[1]
STUDY = OWNER / "successors/thermal-offset-cancellation-v1"
RECEIPT = OWNER / "docs/results/2026/11-28/balanced-heat-timing-verification.json"
ANCESTOR = "successors/balanced-heat-timing-v1/results/export-manifest.json"

WRAPPER = r'''
import os, pathlib, runpy, socket, sys
original, entry, *args = sys.argv[1:]
owner = pathlib.Path(original)
script = pathlib.Path(entry).resolve()
sys.path.insert(0, str(script.parent))
denied = {'os.mkdir', 'os.rename', 'os.remove', 'os.rmdir', 'os.chmod', 'os.utime',
          'os.link', 'os.symlink', 'os.truncate', 'os.system', 'subprocess.Popen', 'os.posix_spawn', 'os.fork'}

def original_path(name):
    return isinstance(name, (bytes, str, os.PathLike)) and pathlib.Path(os.fsdecode(name)).resolve().is_relative_to(owner)

def guard(event, args):
    if event.startswith('socket.') or event in denied:
        raise PermissionError(event)
    if event == 'open':
        path, _, flags = args
        if original_path(path) or flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC):
            raise PermissionError(event)
    if event in ('os.listdir', 'os.scandir') and original_path(args[0]):
        raise PermissionError(event)

sys.addaudithook(guard)
for probe in (socket.socket, lambda: socket.getaddrinfo('example.invalid', 443),
              lambda: (owner / 'README.md').read_bytes(), lambda: pathlib.Path('probe').write_bytes(b'x'),
              lambda: pathlib.Path('probe-dir').mkdir(), lambda: os.system(':')):
    try:
        probe()
    except PermissionError:
        continue
    raise RuntimeError('isolation probe allowed')
sys.argv = [str(script), *args]
runpy.run_path(str(script), run_name='__main__')
'''


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def paths_for(freeze_pin, study_pin):
    freeze = STUDY / "freeze.json"
    require(digest(freeze) == freeze_pin, "pinned offset-cancellation method")
    method = json.loads(freeze.read_text())
    require(digest(RECEIPT) == method["timing_receipt_sha256"], "pinned timing receipt")
    old = json.loads(RECEIPT.read_text())["files_sha256"]
    require(digest(OWNER / ANCESTOR) == old[ANCESTOR], "pinned calibrated-timing file list")
    files = {OWNER / p: h for p, h in json.loads((OWNER / ANCESTOR).read_text())["files_sha256"].items()}
    for path, pin in old.items():
        name = OWNER / path
        require(name not in files or files[name] == pin, "have one consistent hash per input")
        files[name] = pin
    files[RECEIPT] = method["timing_receipt_sha256"]
    files.update({STUDY / n: h for n, h in method["files_sha256"].items()})
    files[freeze] = freeze_pin
    files[STUDY / "results/study.json"] = study_pin
    first = STUDY / "results/first-attempt.json"
    files[first] = digest(first)
    files[Path(__file__).resolve()] = digest(Path(__file__))
    return files


def verify(freeze_pin, study_pin, runtimes):
    files = paths_for(freeze_pin, study_pin)
    size = sum(p.stat().st_size for p in files)
    require(size <= 64 * 1024**2, "bounded hardlinked input stage")
    with TemporaryDirectory(prefix="ae06-offset-", dir="/private/tmp") as tmp:
        stage = Path(tmp) / OWNER.name
        for src, expected in files.items():
            require(src.resolve() == src and src.is_relative_to(OWNER) and digest(src) == expected, "confined verified source")
            dst = stage / src.relative_to(OWNER)
            dst.parent.mkdir(parents=True, exist_ok=True)
            os.link(src, dst)
            require(digest(dst) == expected, "same staged source bytes")
        require(not (stage / ".git").exists(), "Gitless staged files")
        audit = None
        negative = {}
        for action, runtime in runtimes.items():
            cmd = [runtime, "-I", "-S", "-B", "-c", WRAPPER, str(OWNER), str((STUDY / "run_offset.py").relative_to(OWNER)),
                   action, "--freeze-sha256", freeze_pin, "--study-sha256", study_pin]
            got = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=900)
            require(got.returncode == 0, got.stderr)
            if action == "audit":
                audit = json.loads(got.stdout)
                require(audit["status"] == "PASS" and audit["study_sha256"] == study_pin, "same independent audit")
                cmd[-1] = "0" * 64
                negative[action] = "wrong study pin rejected"
            else:
                require(got.stdout.strip() == study_pin, "byte-identical offset study replay")
                cmd[-3] = "0" * 64
                negative[action] = "wrong freeze pin rejected"
            bad = subprocess.run(cmd, cwd=stage, text=True, capture_output=True, timeout=20)
            require(bad.returncode != 0 and "pinned" in bad.stderr, "wrong study or freeze hash unexpectedly admitted")
    require(not Path(tmp).exists() and all(digest(src) == p for src, p in files.items()), "temporary stage removed with retained source")
    return {"status": "PASS", "freeze_sha256": freeze_pin, "study_sha256": study_pin,
            "byte_identical_replay": True, "independent_audit": audit, "wrong_pin_controls": negative,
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
