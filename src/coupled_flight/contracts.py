"""Explicit SI signal contracts. No implicit conversion at coupling boundaries."""

import math


class ContractError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ContractError(message)


def finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


EDGE_SPECS = {
    "motion-sensor": ("motion", "sensor", "m", "ENU"),
    "sensor-estimator": ("sensor", "estimator", "m", "ENU"),
    "estimator-controller": ("estimator", "controller", "m", "ENU"),
    "controller-propulsion": ("controller", "propulsion", "m/s", "ENU"),
    "propulsion-battery": ("propulsion", "battery", "W", "scalar"),
    "battery-propulsion": ("battery", "propulsion", "W", "scalar"),
    "battery-thermal": ("battery", "thermal", "W", "scalar"),
    "thermal-battery": ("thermal", "battery", "K", "scalar"),
    "propulsion-motion": ("propulsion", "motion", "W", "scalar"),
    "motion-thermal": ("motion", "thermal", "m/s", "ENU"),
}


def graph(step_s=0.5):
    return {"schema": "ae06-graph-v1", "edges": [
        {"id": key, "producer": a, "consumer": b, "unit": unit, "frame": frame,
         "clock": "simulation", "sample_s": step_s, "hold": "left", "delay_s": 0,
         "causality": "sample_at_or_before_tick", "missing": "hold_then_fallback"}
        for key, (a, b, unit, frame) in EDGE_SPECS.items()]}


def validate_graph(record):
    require(record.get("schema") == "ae06-graph-v1", "unknown graph version")
    edges = record["edges"]
    require(len(edges) == len(EDGE_SPECS) and {e["id"] for e in edges} == set(EDGE_SPECS), "incomplete/duplicate coupling edges")
    for e in edges:
        require(tuple(e[k] for k in ("producer", "consumer", "unit", "frame")) == EDGE_SPECS[e["id"]], "incompatible units/frame/endpoints")
        require(e["clock"] == "simulation", "incompatible clock")
        require(finite(e["sample_s"]) and e["sample_s"] > 0, "invalid sampling interval")
        require(finite(e["delay_s"]) and e["delay_s"] == 0, "static graph edges require zero delay; use scenario delay faults")
        require(e["hold"] == "left" and e["causality"] == "sample_at_or_before_tick" and e["missing"] == "hold_then_fallback", "unsupported signal semantics")


def validate_signals(samples, edge):
    previous = -math.inf
    for s in samples:
        require(s["clock"] == edge["clock"] and s["unit"] == edge["unit"] and s["frame"] == edge["frame"], "signal contract mismatch")
        require(finite(s["time_s"]) and s["time_s"] > previous, "nonmonotonic timestamps")
        require(s["quality"] in ("good", "stale", "missing"), "unknown quality")
        require((s["value"] is None) == (s["quality"] == "missing"), "missingness flag mismatch")
        require(s["value"] is None or finite(s["value"]), "nonfinite signal")
        previous = s["time_s"]


def ned_to_enu(vector):
    require(len(vector) == 3 and all(finite(v) for v in vector), "invalid spatial vector")
    return [vector[1], vector[0], -vector[2]]


def validate_scenario(s):
    require(s.get("schema") == "ae06-scenario-v1", "unknown scenario version")
    require(s["frame"] == "ENU" and s["clock"] == "simulation", "scenario frame/clock mismatch")
    require(s["initial"]["soc"] > 0 and s["initial"]["soc"] <= 1, "invalid initial charge")
    require(240 <= s["ambient_K"] <= 330 and 0.5 <= s["resistance_scale"] <= 3, "outside toy-model domain")
    require(s["duration_s"] > 0 and s["stop"]["minimum_soc"] > 0, "invalid stop conditions")
    for k, v in s["initial"].items():
        require(finite(v), "nonfinite initial state: " + k)
    for name in ("targets", "faults"):
        previous = -1
        for e in s[name]:
            require(finite(e["time_s"]) and previous < e["time_s"] <= s["duration_s"], "nonmonotonic event schedule")
            previous = e["time_s"]
            if name == "targets":
                require(finite(e["altitude_m"]) and 0 <= e["altitude_m"] <= 500, "invalid mission target")
            else:
                require(e["type"] in ("sensor_dropout", "sensor_bias", "delay", "derate", "gust", "solver_failure"), "unknown fault")
                require(finite(e["value"]), "nonfinite fault")
                if e["type"] in ("delay", "derate"):
                    require(0 <= e["value"] <= (5 if e["type"] == "delay" else 1), "invalid fault range")
    require(s["targets"] and s["targets"][0]["time_s"] == 0, "mission must start at zero")
    require(all(finite(j) and abs(j) <= 0.05 for j in s["jitter_s"]), "invalid scheduler jitter")
    require(len(s["jitter_s"]) >= math.ceil(s["duration_s"]) + 1, "incomplete jitter tape")
