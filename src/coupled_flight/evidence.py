"""Evidence comparisons, typed file adapters and claim-level dispositions."""

from bisect import bisect_left
import hashlib
import json
from pathlib import Path
from statistics import mean
from .contracts import finite, require, validate_graph, validate_scenario


def validate_model(card):
    require(card["schema"] == "ae06-model-v1" and card["evidence_class"] == "synthetic_fixture", "unsupported model evidence/version")
    require(card["calibration_evidence"] == [] and card["no_independent_validation_evidence"] is True, "toy model has no empirical evidence")
    require(card["intended_use"] and card["domain"] and card["unsupported_effects"] and card["equations_ref"], "incomplete applicability card")
    for key, value in card["parameters"].items():
        require(finite(value) and value > 0, "invalid model parameter: " + key)
    require(0 < card["parameters"]["motor_efficiency"] <= 1, "invalid efficiency")


def import_artifact(root, envelope):
    """Import a local typed AE-06 payload, never a mutable sibling package."""
    root = Path(root).resolve()
    require(envelope["schema_version"] == "0.1.0", "unknown envelope")
    locator = envelope["payload_path"]
    require(not Path(locator).is_absolute() and ":" not in locator and ".." not in Path(locator).parts, "unsafe payload locator")
    path = (root / locator).resolve()
    require(path.is_relative_to(root), "payload escapes root")
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == envelope["payload_sha256"], "payload digest mismatch")
    payload = json.loads(data)
    validators = {"urn:ae06:model:v1": validate_model, "urn:ae06:scenario:v1": validate_scenario, "urn:ae06:graph:v1": validate_graph}
    require(envelope["payload_schema"] in validators, "unsupported domain payload; explicit conversion required")
    validators[envelope["payload_schema"]](payload)
    return payload


def disposition(interval, allowed_error):
    lo, hi = interval
    require(all(finite(x) for x in (lo, hi, allowed_error)) and 0 <= lo <= hi and allowed_error >= 0, "invalid claim interval")
    if hi < allowed_error:
        return "passed"
    if lo > allowed_error:
        return "failed"
    return "indeterminate"


def assess_use(dossier, intended_use, scenario_ids):
    """Fail closed when a claim is reused beyond its declared synthetic grid."""
    if intended_use not in dossier["supported_uses"]:
        return {"disposition": "failed", "reason": "unsupported intended use"}
    domain = {sid for claim in dossier["dossiers"] for sid in claim["domain"]["scenario_ids"]}
    if not scenario_ids or not set(scenario_ids).issubset(domain):
        return {"disposition": "indeterminate", "reason": "outside frozen scenario domain"}
    return {"disposition": "passed", "reason": "software exploration domain only"}


def interpolate(samples, t):
    times = [s["time_s"] for s in samples]
    i = bisect_left(times, t)
    if i == 0:
        require(t == times[0], "alignment outside reference support")
        return samples[0]["value"]
    require(i < len(samples), "alignment outside reference support")
    a, b = samples[i-1], samples[i]
    return a["value"] + (b["value"] - a["value"]) * (t-a["time_s"]) / (b["time_s"]-a["time_s"])


def compare_observations(prediction, observation, calibration_campaigns, allowed_error):
    """Estimate offset on a separate synchronization campaign; evaluate held-out data."""
    require(observation["schema"] == "ae06-observation-v1", "unknown observation version")
    require(observation["unit"] == "m" and observation["frame"] == "ENU" and observation["clock"] == "measurement", "observation contract mismatch")
    require(observation["campaign_id"] not in calibration_campaigns, "calibration/evaluation leakage")
    require(observation["alignment_campaign_id"] != observation["campaign_id"], "alignment/evaluation leakage")
    require(observation["measurement_system"] and observation["label_provenance"] and observation["rights_basis"], "missing observation provenance")
    for key in ("timestamp_uncertainty_s", "calibration_uncertainty_m", "maximum_rate_m_s"):
        require(finite(observation[key]) and observation[key] >= 0, "invalid observation uncertainty")
    for samples in (prediction, observation["alignment_samples"], observation["samples"]):
        require(len(samples) >= 2, "insufficient comparison samples")
        require(all(finite(s["time_s"]) and finite(s["value"]) for s in samples), "invalid comparison sample")
        require(all(a["time_s"] < b["time_s"] for a,b in zip(samples, samples[1:])), "nonmonotonic observation")
    offsets = observation["offset_candidates_s"]
    require(len(offsets) >= 2 and all(finite(x) for x in offsets) and all(a < b for a,b in zip(offsets, offsets[1:])), "invalid offset grid")
    def errors(samples, offset):
        return [interpolate(prediction, s["time_s"] - offset) - s["value"] for s in samples]
    offset = min(offsets, key=lambda x: mean(v*v for v in errors(observation["alignment_samples"], x)))
    error = errors(observation["samples"], offset)
    rmse = mean(v*v for v in error)**0.5
    alignment_u = max(b-a for a,b in zip(offsets, offsets[1:]))/2 + observation["timestamp_uncertainty_s"]
    bound = observation["calibration_uncertainty_m"] + observation["maximum_rate_m_s"] * alignment_u
    interval = [max(0, rmse-bound), rmse+bound]
    physical = observation["evidence_class"] == "independent_measurement"
    require(physical or observation["evidence_class"] == "synthetic_fixture", "unknown evidence class")
    return {"rmse_m": rmse, "discrepancies_m": error, "offset_s": offset, "alignment_uncertainty_s": alignment_u,
            "measurement_uncertainty_m": observation["calibration_uncertainty_m"], "error_interval_m": interval,
            "disposition": disposition(interval, allowed_error), "physical_validation": physical,
            "campaign_id": observation["campaign_id"], "evidence_class": observation["evidence_class"]}
