"""Low-order vertical ENU model; equations and applicability in model_cards/."""

import math
from .contracts import require, validate_graph, validate_scenario

ARMS = ("loose", "coupled", "two_node")
FIELDS = ("z_m", "vz_m_s", "soc", "core_K", "surface_K", "chemical_J", "terminal_J", "ohmic_J", "shaft_J", "motor_heat_J", "rejected_J", "charge_C")


def battery(power_W, soc, temperature_K, card, resistance_scale):
    ocv = card["voltage_V"] * (0.9 + 0.1 * soc)
    resistance = card["resistance_ohm"] * resistance_scale * math.exp((300 - temperature_K) / 80)
    delivered = min(max(power_W, 0), ocv * ocv / (4 * resistance) * 0.95, card["maximum_power_W"])
    current = 2 * delivered / (ocv + math.sqrt(ocv * ocv - 4 * resistance * delivered))
    return delivered, current, current * current * resistance, ocv


def rhs(state, command, forcing, card, arm):
    z, vz, soc, core, surface = state[:5]
    demand = card["base_shaft_W"] + card["mass_kg"] * card["gravity_m_s2"] * command
    demand = max(0, demand / card["motor_efficiency"])
    thermal_factor = max(0.25, min(1, 1 - max(0, core - 310) / 40)) if arm != "loose" else 1
    temperature = core if arm != "loose" else 300
    terminal, current, loss, ocv = battery(min(demand, card["maximum_power_W"] * forcing["derate"] * thermal_factor), soc, temperature, card, forcing["resistance_scale"])
    shaft = terminal * card["motor_efficiency"]
    motion_power = shaft if arm != "loose" else demand * card["motor_efficiency"]
    equilibrium_vz = (motion_power - card["base_shaft_W"]) / (card["mass_kg"] * card["gravity_m_s2"])
    acceleration = (equilibrium_vz - vz) / card["motion_tau_s"] + forcing["gust"]
    motor_heat = terminal - shaft
    # Battery heat includes a fixed illustrative fraction of motor losses.
    heat = loss + card["motor_heat_fraction"] * motor_heat
    cooling = card["cooling_W_K"] * (1 + 0.04 * abs(vz if arm != "loose" else 0))
    if arm == "two_node":
        transfer = card["core_surface_W_K"] * (core - surface)
        rejected = cooling * (surface - forcing["ambient_K"])
        dc = (heat - transfer) / (0.6 * card["heat_capacity_J_K"])
        ds = (transfer - rejected) / (0.4 * card["heat_capacity_J_K"])
    else:
        rejected = cooling * (core - forcing["ambient_K"])
        dc = ds = (heat - rejected) / card["heat_capacity_J_K"]
    return [vz, acceleration, -current / card["capacity_C"], dc, ds,
            ocv * current, terminal, loss, shaft, motor_heat, rejected, current]


def euler_step(y, h, f):
    return [a + h * b for a, b in zip(y, f(y))]


def rk4_step(y, h, f):
    k1 = f(y)
    k2 = f([a + h * b / 2 for a, b in zip(y, k1)])
    k3 = f([a + h * b / 2 for a, b in zip(y, k2)])
    k4 = f([a + h * b for a, b in zip(y, k3)])
    return [a + h * (b + 2*c + 2*d + e) / 6 for a, b, c, d, e in zip(y, k1, k2, k3, k4)]


def simulate(scenario, card, coupling, arm="coupled", step_s=0.5, solver="euler", keep_trace=False):
    validate_scenario(scenario)
    validate_graph(coupling)
    require(arm in ARMS and solver in ("euler", "rk4", "heun"), "unknown model/solver")
    require(solver != "heun" or arm == "coupled", "reference implementation supports the common one-node formulation only")
    require(0 < step_s <= 0.5 and abs(scenario["duration_s"] / step_s - round(scenario["duration_s"] / step_s)) < 1e-9, "unsupported time grid")
    require(all(e["sample_s"] == 0.5 for e in coupling["edges"]), "controller graph must run at 0.5 s")
    initial = scenario["initial"]
    y = [initial["z_m"], initial["vz_m_s"], initial["soc"], initial["temperature_K"], initial["temperature_K"]] + [0.] * 7
    history = [(0., y[0])]
    forcing = {"ambient_K": scenario["ambient_K"], "resistance_scale": scenario["resistance_scale"], "derate": 1., "gust": 0.}
    trace = []
    target_i = fault_i = 0
    target = scenario["targets"][0]["altitude_m"]
    bias = delay = 0.
    dropout = False
    next_tick = 0.
    command = estimate = 0.
    last_observation_s = 0.
    stale_ticks = fallback_ticks = 0
    observed_fault_s = None
    fault_start_s = None
    tracking_sum = 0.
    peak = y[3]
    violations = 0
    intervals = 0
    stop_reason = "duration"
    from .reference import derivative as independent_rhs, trapezoid
    stepper = {"euler": euler_step, "rk4": rk4_step, "heun": trapezoid}[solver]
    evaluate = (lambda state: independent_rhs(state, command, forcing, card)) if solver == "heun" else (lambda state: rhs(state, command, forcing, card, arm))
    for index in range(round(scenario["duration_s"] / step_s)):
        t = round(index * step_s, 10)
        while target_i + 1 < len(scenario["targets"]) and scenario["targets"][target_i+1]["time_s"] <= t:
            target_i += 1
        target = scenario["targets"][target_i]["altitude_m"]
        while fault_i < len(scenario["faults"]) and scenario["faults"][fault_i]["time_s"] <= t:
            event = scenario["faults"][fault_i]
            kind, value = event["type"], event["value"]
            if kind == "solver_failure":
                raise ArithmeticError("scheduled solver failure")
            if kind in ("derate", "gust"):
                forcing[kind] = value
            elif kind == "delay":
                delay = value
            elif kind == "sensor_dropout":
                dropout = bool(value)
            else:
                bias = value
            fault_start_s = t if fault_start_s is None else fault_start_s
            fault_i += 1
        if t + 1e-9 >= next_tick:
            jitter = scenario["jitter_s"][min(int(t), len(scenario["jitter_s"])-1)]
            cutoff = t - delay - abs(jitter)
            if not dropout:
                eligible = next(((ts, z) for ts, z in reversed(history) if ts <= cutoff + 1e-9), None)
                if eligible is not None:
                    last_observation_s, observed = eligible
                    estimate = observed + bias
            age = t - last_observation_s
            stale_ticks += int(age > 0.5)
            fallback = age > 2
            fallback_ticks += int(fallback)
            command = 0. if fallback else max(-1., min(3., 0.12 * (target - estimate)))
            # Only observations and supply delivered by the last completed step are available.
            if fault_start_s is not None and observed_fault_s is None and (fallback or (intervals and last_terminal < 0.8 * last_demand)):
                observed_fault_s = t
            next_tick = t + (1. if jitter > 0.04 else 0.5)
        before = y[:]
        derivative = evaluate(y)
        last_terminal = derivative[6]
        last_demand = max(0, (card["base_shaft_W"] + card["mass_kg"] * card["gravity_m_s2"] * command) / card["motor_efficiency"])
        y = stepper(y, step_s, evaluate)
        if not all(math.isfinite(v) for v in y):
            raise ArithmeticError("nonfinite solver state")
        intervals += 1
        tracking_sum += step_s * (y[0] - target)**2
        peak = max(peak, y[3])
        violations += int(y[3] > scenario["stop"]["temperature_limit_K"])
        history.append((round(t + step_s, 10), y[0]))
        if keep_trace:
            trace.append({"time_s": round(t+step_s, 10), "initial": dict(zip(FIELDS, before)), "state": dict(zip(FIELDS, y)),
                          "command_m_s": command, "target_m": target, "observation_time_s": last_observation_s,
                          "forcing": dict(forcing)})
        if y[2] <= scenario["stop"]["minimum_soc"]:
            stop_reason = "depleted"
            break
        if abs(y[0]) > 1000 or abs(y[1]) > 100:
            stop_reason = "domain_exit"
            break
    elapsed = intervals * step_s
    return {"scenario_id": scenario["scenario_id"], "arm": arm, "solver": solver, "step_s": step_s,
            "status": "completed" if stop_reason == "duration" else "stopped", "stop_reason": stop_reason,
            "intervals": intervals, "elapsed_s": elapsed, "final": dict(zip(FIELDS, y)), "energy_J": y[5],
            "tracking_rmse_m": math.sqrt(tracking_sum / elapsed), "peak_temperature_K": peak,
            "limit_exceedance_s": violations * step_s, "stale_ticks": stale_ticks, "fallback_ticks": fallback_ticks,
            "fault_detection_latency_s": None if observed_fault_s is None else observed_fault_s - fault_start_s,
            "completion": stop_reason == "duration" and abs(y[0] - target) <= 10 and violations == 0,
            "trace": trace}
