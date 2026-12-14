"""Extend the frozen command transport study with the missing integer delays."""

import argparse
import gzip
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
PREVIOUS = HERE.parent / "command-delay-v1"
RECEIPT = "docs/results/2026/12-02/command-delay-first-verification.json"
TOOLS = ("tools/verify_command_delay_sweep_export.py", "tools/verify_offset_export.py")
OUT = HERE / "results"
FREEZE = HERE / "freeze.json"
sys.path.insert(0, str(PREVIOUS))
from run_delay import bind as bind_first, claim, digest, encode, evaluate, load, require


def load_study(path):
    return json.loads(gzip.decompress(path.read_bytes()))


def bind():
    extension = load(HERE / "protocol.json")
    receipt = load(OWNER / RECEIPT)
    require(digest(OWNER / RECEIPT) == extension["parent_receipt_sha256"] and receipt["status"] == "PASS",
            "pinned predecessor receipt")
    files = receipt["files_sha256"]
    require(all(digest(OWNER / name) == pin for name, pin in files.items()), "verified predecessor payload")
    plan, card, cases, comparator, first_method = bind_first()
    require(load(PREVIOUS / "freeze.json") == first_method, "pinned predecessor method")
    parent_study = PREVIOUS / "results/study.json.gz"
    require(digest(parent_study) == receipt["study_sha256"], "pinned predecessor study")
    original = load_study(parent_study)
    require(original["study"] == plan["study"] and original["freeze_sha256"] == receipt["freeze_sha256"],
            "same predecessor result and freeze")
    main = load(OWNER / "experiments/main-protocol.json")
    require(extension["tracking_increment_threshold_m"] == main["claim_thresholds"]["tracking_m"], "native tracking threshold")
    old = plan["transport_delay_s"]
    extra = extension["transport_delay_s"]
    require(set(old) & set(extra) == {0} and sorted(set(old) | set(extra)) == extension["joined_transport_delay_s"],
            "nonoverlapping positive delays and shared control")
    method = {
        "study": extension["study"],
        "parent_files_sha256": files | {name: digest(OWNER / name) for name in (RECEIPT, *TOOLS)},
        "files_sha256": {name: digest(HERE / name) for name in ("README.md", "protocol.json", "run_delay.py", "audit_sweep.py")},
    }
    return plan | extension, card, cases, comparator, method, original


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("action", choices=("seal", "capture", "replay", "audit"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    plan, card, cases, comparator, method, original = bind()
    if args.action == "seal":
        require(not OUT.exists(), "fresh sweep")
        claim(FREEZE, method)
        print(digest(FREEZE))
        return
    require(load(FREEZE) == method and digest(FREEZE) == args.freeze_sha256, "pinned sweep method")
    mark = {"study": plan["study"], "freeze_sha256": args.freeze_sha256}
    attempt, result = OUT / "first-attempt.json", OUT / "study.json.gz"
    if args.action == "capture":
        OUT.mkdir()
        claim(attempt, mark)
    else:
        require(load(attempt) == mark and digest(result) == args.study_sha256, "pinned first sweep outcome")
    if args.action == "audit":
        from audit_sweep import audit
        summary = audit(plan, card, cases, comparator, original, load_study(result))
        print(encode(summary | {"study_sha256": args.study_sha256}).decode(), end="")
        return
    encoded = encode(evaluate(plan, card, cases, comparator, mark))
    if args.action == "capture":
        with result.open("xb") as writer:
            writer.write(gzip.compress(encoded, mtime=0))
    else:
        require(gzip.decompress(result.read_bytes()) == encoded, "byte-identical uncompressed sweep")
    print(digest(result))


if __name__ == "__main__":
    main()
