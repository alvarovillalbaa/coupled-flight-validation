"""Capture and replay the balanced sensor-port heat certificates."""

import argparse
from fractions import Fraction as Q
from pathlib import Path
import sys

from balance import summarize, witness


HERE = Path(__file__).resolve().parent
OWNER = HERE.parents[1]
BASE = HERE.with_name("core-capacity-peak-v1")
PARENT_RECEIPT = OWNER / "docs/results/2026/11-25/core-capacity-peak-verification.json"
FREEZE = HERE / "freeze.json"
OUT = HERE / "results"
METHOD = ("README.md", "protocol.json", "balance.py", "run_balance.py", "audit_balance.py", "tests/test_balance.py")

sys.path.insert(0, str(BASE))
from peak import observations
from sources import AMBIGUOUS, FINITE, record, source
sys.path.pop(0)


def bind():
    plan = record.load(HERE / "protocol.json")
    record.need(record.sha(PARENT_RECEIPT) == plan["parent_receipt_sha256"], "pinned capacity peak receipt")
    receipt = record.load(PARENT_RECEIPT)
    record.need(receipt["status"] == "PASS" and all(
        record.sha(record.child(OWNER.parent, f)) == pin for f, pin in receipt["files_sha256"].items()),
        "unchanged core-capacity method and results")
    parent = record.load(BASE / "protocol.json")
    baseline = record.load(BASE / "results/study.json")
    audit = record.load(BASE / "results/audit.json")
    record.need(baseline["status"] == audit["status"] == "PASS" and baseline["counts"] == audit["counts"]
                and baseline["freeze_sha256"] == audit["freeze_sha256"] == receipt["freeze_sha256"]
                and len(baseline["rows"]) == parent["source_cards"] == plan["source_cards"],
                "same fully audited thermal matrix")
    cards = list(source(parent))
    freeze = {"version": plan["version"], "parent_receipt_sha256": plan["parent_receipt_sha256"],
              "files_sha256": {name: record.sha(HERE / name) for name in METHOD}}
    return plan, parent, baseline, cards, freeze


def marker(freeze, pin):
    record.need(record.sha(FREEZE) == pin and record.load(FREEZE) == freeze, "externally pinned balanced heat method")
    return {"version": freeze["version"], "freeze_sha256": pin, "exclusive_first_capture": True}


def recorded(claim, pin):
    path = OUT / "study.json"
    record.need(record.load(OUT / "first-attempt.json") == claim, "exclusive balanced heat capture")
    record.need(record.sha(path) == pin, "externally pinned balanced heat outcome")
    return record.load(path)


def compute(plan, parent, baseline, cards, pin):
    ledgers = []
    power, scale = Q(parent["reference_peak_W"]), Q(parent["scale"])
    for (card, original), old in zip(cards, baseline["rows"], strict=True):
        record.need(old["parameter_index"] == card["parameter_index"] and
                    old["source_parameters_sha256"] == original["source_parameters_sha256"], "same thermal card")
        model = tuple(Q(card["parameters"][n]) for n in record.NAMES)
        sensor = observations(parent, model, (scale*model[0], *model[1:]))
        budgets = []
        for item in old["budgets"]:
            tag, duration = item["status"], item["duration"]
            record.need(tag in (FINITE, AMBIGUOUS) and bool(duration) == (tag == FINITE), "inherited closed classification")
            epsilon = item["epsilon_K"]
            upper = None if duration is None else witness(
                duration, power, 2*Q(epsilon)/power, sensor, plan["maximum_wait_power_of_two"])
            budgets.append({"epsilon_K": epsilon, "all_horizon_status": tag, "upper_witness": upper,
                            "fail_through_s": None if duration is None else duration["time_bracket_s"][0]})
        ledgers.append({"parameter_index": old["parameter_index"],
                        "source_parameters_sha256": old["source_parameters_sha256"], "budgets": budgets})
    return {"status": "PASS", "version": plan["version"], "freeze_sha256": pin,
            "reference_peak_W": parent["reference_peak_W"], "rows": ledgers,
            "summary": summarize(ledgers, plan["deadlines_s"])}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("seal", "capture", "replay"))
    cli.add_argument("--freeze-sha256")
    cli.add_argument("--study-sha256")
    args = cli.parse_args()
    *inputs, freeze = bind()
    if args.mode == "seal":
        record.need(not OUT.exists(), "unused balanced heat version")
        record.write(FREEZE, freeze)
        print(record.sha(FREEZE))
        return
    claim = marker(freeze, args.freeze_sha256)
    if args.mode == "capture":
        OUT.mkdir()
        record.write(OUT / "first-attempt.json", claim)
    else:
        recorded(claim, args.study_sha256)
    result = compute(*inputs, args.freeze_sha256)
    path = OUT / "study.json"
    if args.mode == "capture":
        record.write(path, result)
    else:
        record.need(path.read_bytes() == record.encoded(result), "byte-identical balanced heat replay")
    print(record.sha(path))


if __name__ == "__main__":
    main()
