# A second calibrated heat input resolves the exact model, not its metrology

Date: 2026-11-20. Version `ae06/dual-heating/1.0.0`.

The [complete study](../../../../successors/dual-heating-v1/results/study.json)
adds a prescribed, separately calibrated heat input at the sensor of the same
positive core/surface/sensor model. With the complete core-to-readout and
sensor-to-readout transfers at one fixed cooling setting, all six model
parameters have a unique positive solution. Cooling is inferred from the
transfer, rather than supplied as an independent fact. The inverse receives
only P,N, with no source parameters, total capacity or capacity split.

All 576 old cases and both setting roles remain: **1,152 setting views, each
with one solution, cover 576 unique network/setting cards**. Duplicate roles remain duplicates,
without new observations, specimens or independent confirmation. The old
324 two-candidate, 108 continuum and 144 insufficient-cooling labels remain
unchanged in their original experiment. This successor changes the input topology.

## What the extra input adds

For core heat Qc and sensor heat Qm, let Hc=Tm/Qc=1/P(s) and Hm=Tm/Qm=N(s)/P(s),
where P is cubic and N quadratic, in ascending powers. Absolute gain matters;
knowing poles or arbitrarily normalized coefficients is insufficient. The
[derivation](../../../../successors/dual-heating-v1/reference.md) gives

```text
h=P0,                 g=h/(N0−1),
Cm=P3/N2,             x=(Cm*N0+g*N1−P1)/g,
Cs=g*N2/x,            Cc=g*N1−Cs−x*(h+g),
k=Cc/x.
```

Positive reconstructed parameters, P2=Cm*N1+g*N2 and complete coefficient
reconstruction qualify the exact model. The formulas determine every positive
real solution, so uniqueness is global within this topology. The implementation
uses exact rationals; it is not a noisy-data estimator.

All 1,944 old witness views are retained. The added input distinguishes 1,224
nontrivial alias views; 720 views replay the original source network. The
216 repeated-root setting certificates cover whole open continua through
N0=1+h*t/(S−c), whose derivative is strictly positive on 0<c<S. Three witnesses
alone are not offered as proof of that continuum statement. A separate control
also retains twins whose sensor-input DC gains agree but higher coefficients
differ; DC alone is not universally sufficient.

## Calibration remains an independent requirement

If actual heat equals an unknown common gain eta times both nominal commands,
and no independent absolute cooling or other thermal reference is supplied,
multiply all capacities, all conductances including cooling, and eta by alpha>0.
The state and command-input matrices are unchanged. All temperatures coincide
for every command history and identical initial state, while absolute stored
energy and heat scale by alpha. The written proof covers the whole positive
family; **2,304 registered scale views** retain alpha=1/2 and 2 as exact controls.

For the first authored setting, the ideal calibrated inverse returns the values
below. A second authored network with half the actual heat per nominal command
has identical command-to-temperature transfers when no independent thermal scale
is known. These are mathematical cards, not measured equipment parameters.

| Parameter | Unit-gain model | Half-gain alternative | Units |
| --- | --- | --- | --- |
| Cc | 450 | 225 | J/K |
| Cs | 1350 | 675 | J/K |
| Cm | 9/2 | 9/4 | J/K |
| k | 6 | 3 | W/K |
| g | 3/25 | 3/50 | W/K |
| h | 28/5 | 14/5 | W/K |

An independently known h would exclude this scale family, because the
alternative changes h. The counterexample therefore does not establish
nonidentifiability under the older experiment's independently known cooling
facts. It establishes the need to justify the new experiment's absolute scale.
Conservation remains valid at every scale:

```text
stored_energy_rate = Qc + Qm − h*Ts.
```

There is no practical heat-input duration, bandwidth, noise budget, instrument
rating or hardware procedure in this result. Actual heat delivery and node
placement, readout/clock gain, initialization and unchanged network properties
require independent experimental support before interpreting coefficients.

## Verification and retained boundaries

The [audit](../../../../successors/dual-heating-v1/results/audit.json) independently
generates transfers from state/cofactor determinants and inverts them through
polynomial long division. It checks 19,656 determinants, 8,064 transfer
coefficients, all old witness/scale roles and 5,760 stored-energy coefficient
equalities. No primary model is imported. The source, written network and
Fraction library are shared; this is not a formal proof checker or physical
validation.

The [verification](dual-heating-verification.json) binds 20 focused controls
per runtime, four exact study/audit replays on existing Python 3.11/3.12 runtimes,
12 full-report corruptions refused, seven derived FND artifacts / 21 tamper
refusals, and 6,192 CSV rows / 111,168 cells read back. Nine native checks retain
15 units per runtime, all 84 pilot / 672 main slots, the 30 passed / six failed /
27 indeterminate main claims and 12 FND envelopes. Source export and fresh
installation remain storage-gated.

The parent thermometer context was rechecked in
[NIST SP 250-91](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.250-91.pdf),
sections 1.3 and 1.4.1, on 2026-11-20 through official PDF web extraction.
It discusses self-heating and installation-dependent composite thermal response;
that context does not validate this three-node inverse. No local source-body
capture, material parameter or measured response entered the study.

All earlier finite-ramp error-box findings, core-only twins/continua,
clock/nonloading analyses, native negative/indeterminate claims, frozen code and
first outcomes remain unchanged. Extra lead/electronic modes, unknown initial
states, temperature-dependent properties, time-varying cooling and nonlinear
electrothermal/motion feedback remain unqualified. No physical identification,
measurement, hardware, publication or operating authority is supplied. No
environment was installed and recovered laptop data has not been inspected or
merged. The portfolio goal remains active.
