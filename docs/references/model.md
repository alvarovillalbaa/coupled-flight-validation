# Model, clocks and credibility semantics

Last updated: 2026-11-05

This is a hypothetical 20 kg electric aircraft **vertical** motion proxy, not
a flight dynamics model qualified for design. ENU means right-handed east,
north, up about a fictional local origin; only the up component evolves.
NED conversion is `[north,east,down] -> [east,north,-down]`. Mass is constant.

The model card freezes all parameters, supported domain and absent calibration /
validation references. Code and card digests are in each study freeze.
No parameter was fitted to held-out results or physical observations.

Electrical demand is `(base shaft power + m*g*commanded climb rate)/efficiency`,
clipped nonnegative. Open-circuit voltage is `V0*(0.9+0.1*SOC)`, resistance is
`R0*scale*exp((300-core_K)/80)`, and the stable quadratic current solves
`terminal power = (OCV-I*R)*I`. Requested power is limited by the hypothetical
power cap, fault derating, thermal derating and 95% of the quadratic maximum.
`dSOC/dt=-I/capacity_C`; `chemical=terminal+I²R` and
`terminal=shaft+motor heat`. These accounting identities are not cell chemistry.

One-node thermal storage obeys `C*dT/dt=I²R+f*motor heat-h*(T-ambient)`;
`h=h0*(1+0.04*abs(vertical speed))`. Two-node storage splits C 60/40, with
`k*(core-surface)` transfer and convection at the surface. k is uncalibrated;
half/double sensitivity is retained for every endpoint. These are sensitivity
bounds, not posterior intervals. Neither model establishes real temperature.

Vertical speed relaxes over tau to `(delivered shaft power-base power)/(m*g)`
plus a scenario gust acceleration. Altitude integrates speed. The loose arm
uses demanded power for motion, fixed 300 K resistance and disables thermal
derating: it intentionally illustrates an interface error that isolated component
balances can miss. Its motion power is unsuitable for conservation claims.
No potential/kinetic/aerodynamic energy validity claim is made for this proxy.

All ten graph edges declare producer, consumer, unit, scalar/ENU frame,
simulation clock, 0.5 s control sampling, left hold, missingness and causal delay
semantics. Static delays are zero; incompatible static delays fail preflight.
Scenario communication faults supply dynamic sensor delay. Physics solvers run
at 0.5/0.25/0.125 s with a common 0.5 s controller grid and event boundaries.
The frozen jitter tape represents acquisition lateness and a missed controller
tick when lateness exceeds 0.04 s. This is quantized scheduler robustness,
not measured host latency. It is shared across all paired arms/refinements.

At a control tick only history at/before `tick-delay-abs(jitter)` is read.
The estimator holds the last observation (including bias) and the controller
clips `0.12*(target-estimate)` to [-1,3] m/s. Age above 2 s invokes the fixed
zero-climb fallback. Supply-shortfall detection uses the previous completed
step. Stale/fallback counts are separate; the dropout schedule preserves
missingness. Fault detection latency is
only a synthetic monitor diagnostic; absence is null, never zero. Each run
resets all state, clocks, history, fault indices and ledgers. Solver errors
raise, while the study retains exceptions as failures; no hidden retries.

Euler and RK4 solve the production equations. The independently coded common
one-node RHS and explicit trapezoidal/Heun method use the same model card and
orchestrator. This checks implementation/solver differences, with common-mode
formulation and scheduler risks. Analytic electrical, relaxation and RC cases
check additional identities. The reference is a simulator, never observations.

Energy is chemical J; temperature is core peak K; tracking is time-integrated
altitude RMSE m. Completion requires full duration, final error <=10 m and no
temperature-limit exceedance; numerical execution can be valid while mission
completion is false. Limits are authored software thresholds, not safe limits.
Primary energy refinement below 1% is a screening gate only. A closer decision
needs a tighter convergence study. Diagnostic metrics remain in raw outputs.

Each family/arm/metric dossier preserves signed discrepancies, separate solver
and parameter bounds, dependency assumptions, finite-grid error envelope,
absolute threshold and disposition. Sum bounds conservatively; no Gaussian
independence assumption. Inclusive boundary overlap is indeterminate. Missing
physical model error and measurement uncertainty remain unbounded/unavailable.
`assess_use` rejects operational uses and marks unseen scenarios indeterminate.

Observation replay accepts provenance, rights basis, units/frame/clock,
measurement/calibration uncertainty and independent campaign IDs. Offset is
estimated from a separate synchronization campaign; evaluation campaign cannot
overlap calibration. Grid half-width plus timestamp uncertainty becomes a
conservative timing bound via the declared maximum rate. It cannot infer that
user-supplied independence metadata is true. No real observation payload is
included. See the [measurement plan](../../validation/measurement-plan.md).

The intended-use and credibility approach is informed by
[NASA-STD-7009B](https://standards.nasa.gov/standard/NASA/NASA-STD-7009), inspected
2026-11-05 (official landing page and B PDF). Its scope makes acceptance criteria
project-specific; this work claims no NASA review, compliance or endorsement.
