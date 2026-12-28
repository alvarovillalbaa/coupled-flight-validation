"""File comparison CLI and source-bound exploratory clock counterexamples."""

import argparse
from collections import Counter
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
from bounded_observation import compare
from fixtures import example, identified_ramp, _series


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cases():
    disconnected = example()
    disconnected["request_id"] = "T2-disconnected-offsets"
    disconnected["synchronization_prediction"] = _series("T2-sync", True,
        [(-2., 0.), (0., 0.), (1., 1.), (2., 0.), (3., 1.), (4., 0.), (6., 0.)])
    disconnected["synchronization_observation"] = _series("T2-sync", False, [(3., .5), (3.2, .7)])
    disconnected["protocol"].update(offset_domain_s=[0., 3.], synchronization_sample_times_s=[3., 3.2])
    missing_evaluation = identified_ramp()
    missing_evaluation["evaluation_observation"]["samples"].pop()
    missing_synchronization = identified_ramp()
    missing_synchronization["synchronization_observation"]["samples"] = []
    incompatible = identified_ramp()
    incompatible["synchronization_observation"]["samples"][1]["value_m"] = 100.
    declared = identified_ramp()
    for name in ("synchronization_observation", "evaluation_observation"):
        declared[name]["evidence_class"] = "declared_measurement"
    result = dict(flat_ambiguous=example(), identified_ramp=identified_ramp(),
                  disconnected_offsets=disconnected, missing_evaluation=missing_evaluation,
                  missing_synchronization=missing_synchronization,
                  incompatible_synchronization=incompatible, declared_measurement_label=declared)
    for name, request in result.items():
        request["request_id"] = "ae06-diagnostic-"+name
    return result


def diagnostic():
    # Read every original frozen binding before invoking the legacy comparator.
    frozen = json.loads((ROOT/"experiments/main-freeze.json").read_text())
    for relative, expected in frozen["files"].items():
        if sha(ROOT/relative) != expected:
            raise ValueError("frozen baseline source drift: "+relative)
    sys.path.insert(0, str(ROOT/"src"))
    from coupled_flight.evidence import compare_observations
    request = example()
    prediction = [{"time_s": row["time_s"], "value": row["value_m"]}
                  for row in request["evaluation_prediction"]["samples"]]
    observation = json.loads((ROOT/"examples/observation.json").read_text())
    observation.update(timestamp_uncertainty_s=0, calibration_uncertainty_m=0,
                       maximum_rate_m_s=1, offset_candidates_s=[0, 1, 2],
                       alignment_samples=[{"time_s": 2.5, "value": 0}, {"time_s": 3., "value": 0}],
                       samples=[{"time_s": 8, "value": 1}, {"time_s": 9, "value": 2}])
    old = compare_observations(prediction, observation, [], .3)
    declared = deepcopy(observation)
    declared["evidence_class"] = "independent_measurement"
    falsely_promoted = compare_observations(prediction, declared, [], .3)
    assert old["error_interval_m"] == [1.5, 2.5] and old["disposition"] == "failed"
    assert falsely_promoted["physical_validation"] is True
    protocol = json.loads((HERE/"protocol.json").read_text())
    requests = cases()
    assert list(requests) == protocol["cases"]
    rows = []
    for name, candidate in requests.items():
        result = compare(candidate)
        assert result["conditional_numeric_disposition"] == protocol["expected_conditional_dispositions"][name]
        assert result["physical_validation"] is False and result["empirical_acceptance"] == "not_established"
        rows.append({"case": name, "request": candidate, "result": result})
    files = [HERE/"bounded_observation.py", HERE/"fixtures.py", HERE/"assess.py", HERE/"protocol.json", HERE/"examples/request.json", HERE/"verify_source_export.py",
             *sorted((HERE/"tests").glob("*.py")), ROOT/"experiments/main-freeze.json"]
    return {
        "protocol_id": protocol["protocol_id"], "stage": protocol["stage"],
        "scheduled_cases": len(requests), "attempted_cases": len(rows),
        "conditional_dispositions": dict(Counter(row["result"]["conditional_numeric_disposition"] for row in rows)),
        "baseline_frozen_bindings_verified": len(frozen["files"]),
        "source_sha256": {str(path.relative_to(ROOT)): sha(path) for path in files},
        "legacy_authored_counterexample": {
            "measurement_values_are_authored": True, "legacy_bug_output": old,
            "known_compatible_offset_s": 2., "known_offset_evaluation_rmse_m": 0.,
            "legacy_false_physical_validation_promotion": falsely_promoted["physical_validation"],
            "interpretation": "Retained defect demonstration; the legacy true flag is not physical evidence"
        },
        "rows": rows, "new_measurements": 0, "independent_holdout": False,
        "physical_validation": False, "flight_authority": "none",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--write-diagnostic", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.input:
        if args.check or args.write_diagnostic:
            parser.error("input comparison is separate from the retained diagnostic")
        result = compare(json.loads(args.input.read_text()))
        if args.output:
            with args.output.open("x") as stream:
                stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n")
        else:
            print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
    else:
        if args.output or (args.check and args.write_diagnostic):
            parser.error("choose a diagnostic write or check without an output override")
        result = diagnostic()
        target = HERE/"results/diagnostic.json"
        if args.write_diagnostic:
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("x") as stream:
                stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n")
        if args.check and result != json.loads(target.read_text()):
            raise SystemExit("diagnostic or source drift; preserve first evidence and use a successor")
        print(json.dumps({"status": "PASS", "cases": result["attempted_cases"],
                          "conditional_dispositions": result["conditional_dispositions"],
                          "physical_validation": False}, sort_keys=True))
