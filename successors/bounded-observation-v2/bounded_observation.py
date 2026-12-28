"""Conservative constant-clock-offset sets for declared scalar point series."""

from copy import deepcopy
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path

VERSION = "ae06-bounded-observation/2.0.0"
_IMPLEMENTATION_SHA256 = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
_TIME_PAD_S = 1e-9
_VALUE_PAD_M = 1e-8
_MAX_SAMPLES = 256


def digest(value):
    try:
        raw = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    except (TypeError, ValueError) as exc:
        raise ValueError("finite JSON records required") from exc
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def _fields(record, names):
    _require(isinstance(record, dict) and set(record) == set(names.split()), "unsupported record fields")


def _text(value):
    _require(isinstance(value, str) and bool(value.strip()), "nonempty identity/provenance required")


def _number(value, low=-1e6, high=1e6):
    _require(type(value) in (int, float) and low <= value <= high and math.isfinite(value),
             "unsupported finite numeric domain")


def _identities(values):
    _require(isinstance(values, list), "identity list required")
    for value in values:
        _text(value)
    _require(len(set(values)) == len(values), "duplicate identities")
    return set(values)


def _times(values):
    _require(isinstance(values, list) and 2 <= len(values) <= _MAX_SAMPLES,
             "registered point grid must contain 2..256 samples")
    for value in values:
        _number(value)
    _require(all(b-a >= 1e-6 for a, b in zip(values, values[1:])), "ordered distinct time grid required")


def _series(series, prediction):
    names = "schema campaign_id compared_system_id frame_origin_id quantity unit frame clock clock_relationship_id evidence_class provenance samples "
    names += "reconstruction" if prediction else "uncertainty_semantics"
    _fields(series, names)
    _require(series["schema"] == "ae06-point-series-v2", "unsupported series schema")
    for name in ("campaign_id", "compared_system_id", "frame_origin_id", "clock_relationship_id"):
        _text(series[name])
    _require((series["quantity"], series["unit"], series["frame"]) ==
             ("vertical_position", "m", "ENU_up"), "unsupported quantity/unit/frame")
    _require(series["clock"] == ("reference" if prediction else "measurement"), "unsupported clock")
    if prediction:
        _require(series["reconstruction"] == "piecewise_linear", "explicit linear reconstruction required")
        _require(series["evidence_class"] in ("simulation", "synthetic_fixture"), "unsupported reference evidence")
    else:
        _require(series["uncertainty_semantics"] == "simultaneous_absolute_bounds",
                 "standard deviations are not absolute metrology bounds")
        _require(series["evidence_class"] in ("declared_measurement", "synthetic_fixture"),
                 "measurement declarations remain unverified")
    provenance = series["provenance"]
    _fields(provenance, "source version rights_basis allowed_uses source_description calibration_reference")
    for name in ("source", "version", "rights_basis", "source_description", "calibration_reference"):
        _text(provenance[name])
    _require("research_comparison" in _identities(provenance["allowed_uses"]), "research use not declared")
    samples = series["samples"]
    _require(isinstance(samples, list) and len(samples) <= _MAX_SAMPLES, "bounded sample list required")
    if prediction:
        _require(len(samples) >= 2, "reference requires at least two knots")
    previous = None
    for row in samples:
        _fields(row, "time_s value_m" if prediction else
                "time_s value_m value_bound_m timestamp_bound_s quality reason")
        _number(row["time_s"])
        _require(previous is None or row["time_s"]-previous >= 1e-6, "ordered distinct sample times required")
        previous = row["time_s"]
        if prediction:
            _number(row["value_m"])
            continue
        _require(row["quality"] in ("good", "missing", "rejected", "imputed"), "unknown observation quality")
        _require(isinstance(row["reason"], str), "reason must be text")
        for name in ("value_m", "value_bound_m", "timestamp_bound_s"):
            if row[name] is not None:
                _number(row[name], -1e6 if name == "value_m" else 0, 3600 if name == "timestamp_bound_s" else 1e6)
        if row["quality"] == "good":
            _require(all(row[name] is not None for name in ("value_m", "value_bound_m", "timestamp_bound_s")),
                     "good observations need explicit value and absolute bounds")
        else:
            _text(row["reason"])
            if row["quality"] == "missing":
                _require(all(row[name] is None for name in ("value_m", "value_bound_m", "timestamp_bound_s")),
                         "missing samples must remain null")
    digest(series)


def _protocol(protocol):
    _fields(protocol, "schema protocol_id analysis_class registration_reference threshold_basis clock_relationship_id offset_transport synchronization_reference_error_semantics offset_domain_s synchronization_campaign_id evaluation_campaign_id model_calibration_campaign_ids synchronization_sample_times_s evaluation_sample_times_s minimum_sync_coverage_fraction minimum_evaluation_coverage_fraction allowed_rmse_m")
    _require(protocol["schema"] == "ae06-bounded-observation-protocol-v2", "unsupported protocol")
    _require(protocol["analysis_class"] in ("exploratory", "registered_claim"), "unsupported analysis class")
    for name in ("protocol_id", "registration_reference", "threshold_basis", "clock_relationship_id",
                 "synchronization_campaign_id", "evaluation_campaign_id"):
        _text(protocol[name])
    _require(protocol["offset_transport"] == "constant_offset_between_registered_campaigns",
             "clock drift/transport needs a separate model")
    _require(protocol["synchronization_reference_error_semantics"] == "included_in_sample_value_bounds",
             "synchronization must bound reference error as well as meter error")
    calibration = _identities(protocol["model_calibration_campaign_ids"])
    _require(protocol["evaluation_campaign_id"] not in calibration | {protocol["synchronization_campaign_id"]},
             "calibration/synchronization/evaluation campaign overlap")
    domain = protocol["offset_domain_s"]
    _require(isinstance(domain, list) and len(domain) == 2, "closed offset domain required")
    for value in domain:
        _number(value, -3600, 3600)
    _require(domain[0] <= domain[1], "reversed offset domain")
    for name in ("synchronization_sample_times_s", "evaluation_sample_times_s"):
        _times(protocol[name])
    for name in ("minimum_sync_coverage_fraction", "minimum_evaluation_coverage_fraction"):
        _number(protocol[name], 1e-12, 1)
    _number(protocol["allowed_rmse_m"], 0, 1e6)
    digest(protocol)


def _merge(intervals):
    merged = []
    for low, high in sorted(intervals):
        if merged and low <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], high)
        else:
            merged.append([low, high])
    return merged


def _intersect(first, second):
    result, i, j = [], 0, 0
    while i < len(first) and j < len(second):
        low, high = max(first[i][0], second[j][0]), min(first[i][1], second[j][1])
        if low <= high:
            result.append([low, high])
        if first[i][1] < second[j][1]:
            i += 1
        else:
            j += 1
    return _merge(result)


def _inverse_band(knots, low_value, high_value):
    """All reference times whose linear reconstruction is inside a value band."""
    intervals = []
    for left, right in zip(knots, knots[1:]):
        a, b, fa, fb = left["time_s"], right["time_s"], left["value_m"], right["value_m"]
        low, high = max(min(fa, fb), low_value), min(max(fa, fb), high_value)
        if low > high:
            continue
        if fa == fb or (low == min(fa, fb) and high == max(fa, fb)):
            intervals.append([a, b])
        else:
            times = [a+(value-fa)*(b-a)/(fb-fa) for value in (low, high)]
            intervals.append([max(a, min(times)), min(b, max(times))])
    return _merge(intervals)


def _clock_window(knots, time, low_offset, high_offset, timestamp_bound):
    """Exact rational sums of the supplied binary64 inputs and support tests."""
    low = Fraction(time)-Fraction(high_offset)-Fraction(timestamp_bound)
    high = Fraction(time)-Fraction(low_offset)+Fraction(timestamp_bound)
    first, last = knots[0]["time_s"], knots[-1]["time_s"]
    if not Fraction(first) <= low <= high <= Fraction(last):
        return None
    return [low, high]


def _outward(value, lower):
    result = float(value)
    if (lower and Fraction(result) > value) or (not lower and Fraction(result) < value):
        result = math.nextafter(result, -math.inf if lower else math.inf)
    return result


def _value(knots, time):
    for left, right in zip(knots, knots[1:]):
        if left["time_s"] <= time <= right["time_s"]:
            fraction = (time-Fraction(left["time_s"]))/(Fraction(right["time_s"])-Fraction(left["time_s"]))
            return Fraction(left["value_m"])+fraction*(Fraction(right["value_m"])-Fraction(left["value_m"]))
    raise ValueError("reference extrapolation rejected")


def _value_range(knots, low, high):
    values = [_value(knots, low), _value(knots, high)]
    values.extend(Fraction(row["value_m"]) for row in knots if low < row["time_s"] < high)
    return min(values), max(values)


def compare(request):
    """Enclose a shared-offset point RMSE without claiming physical validation."""
    request = deepcopy(request)
    _fields(request, "schema request_id synchronization_prediction synchronization_observation evaluation_prediction evaluation_observation protocol")
    _require(request["schema"] == "ae06-bounded-observation-request-v2", "unsupported request")
    _text(request["request_id"])
    protocol = request["protocol"]
    _protocol(protocol)
    for prefix in ("synchronization", "evaluation"):
        for kind in ("prediction", "observation"):
            series = request[f"{prefix}_{kind}"]
            _series(series, kind == "prediction")
            _require(series["campaign_id"] == protocol[f"{prefix}_campaign_id"], "unregistered campaign")
            _require(series["clock_relationship_id"] == protocol["clock_relationship_id"], "clock relationship mismatch")
        prediction, observation = (request[f"{prefix}_{kind}"] for kind in ("prediction", "observation"))
        _require(prediction["compared_system_id"] == observation["compared_system_id"], "paired physical-system identity mismatch")
        _require(prediction["frame_origin_id"] == observation["frame_origin_id"], "paired coordinate-origin identity mismatch")
        times = protocol[f"{prefix}_sample_times_s"]
        _require({row["time_s"] for row in request[f"{prefix}_observation"]["samples"]} <= set(times),
                 "observation outside registered point grid")
    sync_knots = request["synchronization_prediction"]["samples"]
    sync_rows = {row["time_s"]: row for row in request["synchronization_observation"]["samples"]}
    offsets = [list(protocol["offset_domain_s"])]
    sync_diagnostics, sync_usable = [], 0
    for time in protocol["synchronization_sample_times_s"]:
        row = sync_rows.get(time)
        if row is None or row["quality"] != "good":
            sync_diagnostics.append({"time_s": time, "used": False,
                                     "reason": "not_supplied" if row is None else row["quality"]})
            continue
        sync_usable += 1
        low_offset, high_offset = protocol["offset_domain_s"]
        tau = row["timestamp_bound_s"]
        _require(_clock_window(sync_knots, time, low_offset, high_offset, tau) is not None,
                 "synchronization reference must cover the complete registered clock domain")
        band = row["value_bound_m"]+_VALUE_PAD_M
        times = _inverse_band(sync_knots, row["value_m"]-band, row["value_m"]+band)
        compatible = _merge([[time-high-tau-_TIME_PAD_S, time-low+tau+_TIME_PAD_S]
                             for low, high in times])
        offsets = _intersect(offsets, compatible)
        sync_diagnostics.append({"time_s": time, "used": True,
                                 "compatible_offset_intervals_s": compatible})
    sync_count = len(protocol["synchronization_sample_times_s"])
    sync_coverage = sync_usable/sync_count
    alignment_status = ("incompatible_bounds" if not offsets else
                        "insufficient_coverage" if sync_coverage < protocol["minimum_sync_coverage_fraction"] else
                        "compatible_under_declared_bounds")
    eval_knots = request["evaluation_prediction"]["samples"]
    supplied = {row["time_s"]: row for row in request["evaluation_observation"]["samples"]}
    rows, minimum_squared, maximum_squared = [], [], []
    for time in protocol["evaluation_sample_times_s"]:
        observation = supplied.get(time)
        reason = ("not_supplied" if observation is None else
                  observation["quality"] if observation["quality"] != "good" else
                  "no_compatible_clock_offset" if not offsets else None)
        windows = []
        if reason is None:
            tau = observation["timestamp_bound_s"]
            windows = [_clock_window(eval_knots, time, low, high, tau) for low, high in offsets]
            if any(window is None for window in windows):
                reason = "outside_reference_support"
        row = {"time_s": time, "paired": reason is None, "reason": reason, "observation": observation}
        if reason is None:
            ranges = [_value_range(eval_knots, low, high) for low, high in windows]
            value, bound, pad = (Fraction(observation["value_m"]), Fraction(observation["value_bound_m"]), Fraction(_VALUE_PAD_M))
            low = _outward(min(a for a, b in ranges)-value-bound-pad, True)
            high = _outward(max(b for a, b in ranges)-value+bound+pad, False)
            minimum_abs = 0. if low <= 0 <= high else min(abs(low), abs(high))
            maximum_abs = max(abs(low), abs(high))
            minimum_squared.append(minimum_abs**2)
            maximum_squared.append(maximum_abs**2)
            row.update(residual_enclosure_m=[low, high], reference_time_windows_s=[
                [_outward(a, True), _outward(b, False)] for a, b in windows])
        rows.append(row)
    paired = len(minimum_squared)
    coverage = paired/len(rows)
    rmse = ([max(0., math.nextafter(math.sqrt(math.fsum(minimum_squared)/paired), -math.inf)),
             math.nextafter(math.sqrt(math.fsum(maximum_squared)/paired), math.inf)]
            if paired else None)
    disposition = "indeterminate"
    if (rmse is not None and alignment_status == "compatible_under_declared_bounds"
            and coverage >= protocol["minimum_evaluation_coverage_fraction"]):
        disposition = ("passed" if rmse[1] < protocol["allowed_rmse_m"] else
                       "failed" if rmse[0] > protocol["allowed_rmse_m"] else "indeterminate")
    return {
        "schema": "ae06-bounded-observation-result-v2", "model_version": VERSION,
        "request_id": request["request_id"], "protocol_id": protocol["protocol_id"],
        "input_sha256": {key: digest(value) for key, value in request.items() if key not in ("schema", "request_id")},
        "implementation_sha256": _IMPLEMENTATION_SHA256,
        "calculation_sha256": digest(dict(model=VERSION, request=request, implementation=_IMPLEMENTATION_SHA256)),
        "offset_intervals_s": offsets, "alignment_status": alignment_status,
        "scheduled_synchronization_samples": sync_count, "used_synchronization_samples": sync_usable,
        "synchronization_coverage_fraction": sync_coverage, "synchronization_rows": sync_diagnostics,
        "scheduled_evaluation_samples": len(rows), "paired_evaluation_samples": paired,
        "unpaired_registered_evaluation_samples": len(rows)-paired,
        "evaluation_coverage_fraction": coverage, "rmse_enclosure_m": rmse,
        "metric_scope": "paired_registered_evaluation_points_only",
        "scheduled_grid_rmse_assessment": "same_as_paired_grid" if paired == len(rows) else "not_assessed",
        "allowed_rmse_m": protocol["allowed_rmse_m"], "conditional_numeric_disposition": disposition,
        "rows": rows,
        "uncertainty_semantics": "Conservative enclosure of shared-offset unweighted point RMSE; no independence or probability claim",
        "numeric_padding": {"time_s": _TIME_PAD_S, "value_m": _VALUE_PAD_M,
                            "qualification": "binary64 padding; not machine-verified interval arithmetic"},
        "physical_validation": False, "empirical_acceptance": "not_established",
        "provenance_rights_campaign_independence_and_registration_verified": False,
        "flight_authority": "none",
        "limits": [
            "Clock relationship and reference-error bounds are caller declarations, not verified calibration.",
            "Constant offset transport excludes unmodeled clock drift and campaign-dependent resets.",
            "Sync reference model/interpolation error must be included in the declared value bounds.",
            "Evaluation ranges ignore shared-offset correlation conservatively; they are not an exact attainable RMSE set.",
            "Registered point samples are not independent physical replicates or a time-integrated tracking score.",
            "No physical validation follows from changing a supplied evidence label.",
        ],
    }
