"""Separately implemented low-order equations and explicit trapezoidal solver.

Shared card and orchestration are intentional. This is a cross-code check of
one formulation, with common-mode physics risk; it is not independent truth.
"""

from math import exp, sqrt


def derivative(y, command, forcing, p):
    altitude, speed, charge, temperature = y[:4]
    required = max(0., (p["base_shaft_W"] + p["mass_kg"]*p["gravity_m_s2"]*command)/p["motor_efficiency"])
    voltage = p["voltage_V"]*(0.9+charge/10)
    r = p["resistance_ohm"]*forcing["resistance_scale"]*exp((300-temperature)/80)
    reduction = min(1., max(.25, 1.-max(0., temperature-310)/40))
    output = min(required, p["maximum_power_W"]*forcing["derate"]*reduction,
                 .95*voltage**2/(4*r), p["maximum_power_W"])
    amps = (voltage-sqrt(voltage**2-4*r*output))/(2*r)
    resistive = amps**2*r
    mechanical = output*p["motor_efficiency"]
    wasted_motor = output-mechanical
    convection = p["cooling_W_K"]*(1+abs(speed)/25)*(temperature-forcing["ambient_K"])
    temperature_rate = (resistive+p["motor_heat_fraction"]*wasted_motor-convection)/p["heat_capacity_J_K"]
    vertical_acceleration = ((mechanical-p["base_shaft_W"])/(p["mass_kg"]*p["gravity_m_s2"])-speed)/p["motion_tau_s"]+forcing["gust"]
    return [speed, vertical_acceleration, -amps/p["capacity_C"], temperature_rate, temperature_rate,
            voltage*amps, output, resistive, mechanical, wasted_motor, convection, amps]


def trapezoid(y, dt, function):
    left = function(y)
    trial = [x+dt*d for x,d in zip(y,left)]
    right = function(trial)
    return [x+dt*(a+b)/2 for x,a,b in zip(y,left,right)]
