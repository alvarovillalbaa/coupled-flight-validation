"""Verify only this bounded successor's gitless runtime/tests, with sockets denied."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bounded_observation import compare


def verify():
    paths = [Path(name) for name in ("bounded_observation.py", "fixtures.py", "assess.py",
                                    "examples/request.json", "tests/test_bounded.py")]
    request = json.loads((HERE/"examples/request.json").read_text())
    expected = compare(request)
    with tempfile.TemporaryDirectory(prefix="ae06-bounded-export-") as temporary:
        workspace = Path(temporary)
        exported, deny = workspace/"source", workspace/"deny"
        exported.mkdir()
        deny.mkdir()
        for relative in paths:
            target = exported/relative
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(HERE/relative, target)
        (deny/"sitecustomize.py").write_text(
            "import socket\n"
            "def denied(*args, **kwargs):\n    raise RuntimeError('AE06 bounded export network denied')\n"
            "class DeniedSocket(socket.socket):\n"
            "    def __new__(cls, *args, **kwargs):\n        return denied()\n"
            "socket.socket=DeniedSocket\n"
            "socket.getaddrinfo=denied\n"
            "socket.gethostbyname=denied\n")
        env = dict(os.environ, PYTHONPATH=str(deny)+os.pathsep+str(exported), PYTHONDONTWRITEBYTECODE="1")
        for probe in ("import socket; socket.socket()", "import socket; socket.getaddrinfo('example.invalid',443)"):
            result = subprocess.run([sys.executable, "-B", "-c", probe], cwd=exported,
                                    env=env, capture_output=True, text=True)
            assert result.returncode != 0 and "AE06 bounded export network denied" in result.stderr
        tests = subprocess.run([sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                               cwd=exported, env=env, capture_output=True, text=True, check=True)
        match = re.search(r"Ran (\d+) tests", tests.stderr)
        assert match and int(match.group(1)) == 18
        cli = subprocess.run([sys.executable, "-B", "assess.py", "--input", "examples/request.json"],
                             cwd=exported, env=env, capture_output=True, text=True, check=True)
        assert json.loads(cli.stdout) == expected
        assert not (exported/".git").exists()
        assert sorted(str(path.relative_to(exported)) for path in exported.rglob("*") if path.is_file()) == sorted(str(p) for p in paths)
    assert not workspace.exists()
    return {
        "status": "PASS", "scope": "successor runtime, CLI and 18 T2 tests only; legacy source export not reissued",
        "python_version": platform.python_version(),
        "source_sha256": {str(path): hashlib.sha256((HERE/path).read_bytes()).hexdigest() for path in paths},
        "harness_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "exported_file_count": len(paths), "unit_test_methods": 18,
        "socket_construction_probe_denied": True, "dns_probe_denied": True,
        "exported_cli_equals_local_output": True, "gitless": True,
        "temporary_resources_removed": True, "fresh_installation": False,
        "physical_validation": False,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.write and args.check:
        parser.error("choose --write or --check")
    result = verify()
    target = HERE/"results/source-export.json"
    if args.write:
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x") as stream:
            stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n")
    if args.check and result != json.loads(target.read_text()):
        raise SystemExit("source export differs; retain evidence and version the successor")
    print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
