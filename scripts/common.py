"""Portable, deterministic study I/O; no dependency or service installation."""

import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def read(path):
    data = (ROOT / path).read_bytes()
    return json.loads(gzip.decompress(data) if str(path).endswith(".gz") else data)


def write(path, value):
    destination = ROOT / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    data = encoded(value)
    destination.write_bytes(gzip.compress(data, mtime=0) if str(path).endswith(".gz") else data)


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def check_freeze(stage):
    frozen = read(f"experiments/{stage}-freeze.json")
    for path, digest in frozen["files"].items():
        if sha(path) != digest:
            raise ValueError("frozen file changed: " + path)
    return frozen
