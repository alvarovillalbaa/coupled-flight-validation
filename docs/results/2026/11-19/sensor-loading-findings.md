# AE06: a heat-loading sensor changes the inverse problem

The locally frozen three-node study retains 576 authored paired-transfer slots.
Of the 432 pairs with distinct known cooling, 324 have two positive physical
parameter candidates and 108 have a continuous family, despite identical exact
heat-to-sensor transfers. The other 144 slots repeat the same cooling and supply
no second intervention. No baseline pair uniquely identifies the five unknown
parameters in this loading topology. This does not contradict the predecessor's
unique inverse under its different, nonloading-sensor assumption.

Read the [protocol](../../../../successors/sensor-loading-v1/protocol.json),
[inputs](../../../../successors/sensor-loading-v1/inputs.json),
[derivation](../../../../successors/sensor-loading-v1/reference.md) and
[source bindings](../../../../successors/sensor-loading-v1/source-binding.json).
All were locally frozen before the complete matrix. Twelve unique source
core/surface cards are crossed with three sensor/core capacity ratios and four
branch-time ratios, giving 144 new authored systems. Each receives four cooling
ratios. Added sensor capacity stores heat; it is not a delayed observation of
an otherwise unchanged thermal plant. None of these sensor values is measured
or asserted typical of an installed thermometer.

## The new boundary and exact ambiguity

```mermaid
flowchart LR
    Q[Known heat q] --> Core[Core: Cc, Tc]
    Core <-->|k| Surface[Surface: Cs, Ts]
    Surface <-->|g| Sensor[Sensor: Cm, measured Tm]
    Surface -->|h| Ambient[Known ambient]
```

Initial temperature rises are zero, heat is prescribed, the sensor has unit
readout gain and h is independently known. Sensor capacity and coupling are
unknown. Internal exchanges cancel exactly in the total energy balance.
This is an authored lumped thermal network, with no electronic lag, lead loss,
sensor self-heating or nonlinear electrothermal feedback.

Let x=Cc/k and y=Cm/g. Two cooling conditions recover x+y, x*y, Cs, the endpoint
capacity sum S=Cc+Cm and the weighted sum J=x*Cm+y*Cc. They do not label the two
branch times. With unequal roots, the two candidates are exactly
`(Cc,Cs,Cm,k,g)` and `(Cm,Cs,Cc,g,k)`. Their complete transfer denominator is
identical for **every constant h**, so another cooling value alone cannot
separate them within this model.

When x=y=t, every c in the open interval (0,S) gives
`Cc=c,Cm=S-c,k=c/t,g=(S-c)/t` and the same readout transfer. The 108 repeated-root
cases retain this continuum explicitly. Three positive witnesses per family
check the algebra; those three points are not the extent of the family.
All 972 finite/continuum witnesses preserve every affine-in-h coefficient.

The written theorem concerns positive real branches. The finite study uses
positive rational parameters. The exact software reports
UNRESOLVED_NONRATIONAL_ROOTS for non-square rational discriminants rather than
falsely rejecting a possible positive real model. It is not a general
algebraic-number or noise-aware calibration estimator.

## What additional sensor information changes

The following independent information is supplied as an exact hypothetical
fact in separate diagnostic arms. It is not estimated from the same transfer.

| Information supplied | Unique candidates | Two candidates | Continua | Repeated cooling, not evaluated |
|---|---|---|---|---|
| Paired transfer only | 0 | 324 | 108 | 144 |
| Known sensor branch ratio Cm/g | 324 | 0 | 108 | 144 |
| Known sensor capacity Cm | 324 | 108 | 0 | 144 |
| Known sensor capacity Cm and coupling g | 432 | 0 | 0 | 144 |

Known Cm/g labels the sensor branch when the two roots differ but does not
split the repeated-root continuum. This branch coefficient is not the loaded
assembly's observed63%step-response time or a vendor value automatically valid
under another installation.

Known Cm fixes the continuum but leaves two candidates when Cc=Cm: exchanging
k and g then preserves both capacities and the transfer. These are the 108
remaining two-candidate cases in that arm. Knowing both Cm and g resolves the
registered families under the exact assumptions. All conditional unique results
match the authored source card, without claiming a measured parameter recovery.

Both cooling subtraction and branch separation indicators take values3 or201
for the registered distinct cases. Repeated conditions/roots retain nulls.
The201indicator comes from a1%difference. These are specific operation/separation
diagnostics, not full inverse condition numbers, empirical error bounds or
instrument precision requirements.

## Equal sensor response can hide unequal core temperature

At constant heat q, Ts=Tm=q/h but Tc/q=1/h+1/k. All 324 finite twin cases have
different core DC gains. As an example selected after capture, the first case
has h=28/5W/K and the following two exact alternatives:

| Candidate | Cc J/K | Cs J/K | Cm J/K | k W/K | g W/K | Core steady gain K/W, outward |
|---|---|---|---|---|---|---|
| Authored source | 450 | 1350 | 9/2 | 6 | 3/25 | [0.345238095, 0.345238096] |
| Endpoint-reversed alternative | 9/2 | 1350 | 450 | 3/25 | 6 | [8.511904761, 8.511904762] |

Both have the same complete measured transfer for every constant h. This
comparison illustrates hidden-state ambiguity, without asserting that both
cards describe a physically realizable sensor/pack assembly.

For every repeated-root family, the ideal core DC range is
`(1/h+t/S, infinity)`, with an open lower endpoint. The unbounded upper end
follows from allowing core capacity and conductance to approach zero together.
It is an identifiability result under this unconstrained positive model, not
an equipment operating range or a temperature prediction outside linear physics.

Core temperature changes resistance in the older aircraft proxy. Matching this
prescribed-heat/readout transfer therefore cannot establish full electrothermal,
motion, finite-initial-state or closed-loop equivalence. No source feedback
trajectory or native operating threshold was altered.

## Verification and remaining evidence

The primary uses exact rational forward coefficients, root extraction and
candidate/continuum reconstruction. The independent audit imports no primary
physics, design or study module. It independently generates the matrix, expands
six-product3x3state determinants, solves the endpoint system with Cramer's rule
and checks complete all-h signatures using determinants at h=0,1. Its counts
retain 1,152 registered forward determinants, 864 source-signature determinants,
1,944 alias-signature determinants and 1,296 inverse round-trip determinants:
**5,256 exact state determinants**. Every report field is independently rebuilt
under the same written model. This is not independent physical evidence or a
formal proof-assistant result.

Both study and audit replay byte-for-byte in Python3.11and3.12, four phase
replays total. Twenty-four exposed algebra/domain controls pass per runtime.
Twelve complete-report corruptions are refused. Five FND-01 artifacts and15
structured tamper refusals bind the exact evidence, without creating a measured
dataset. The [case table](sensor-loading-cases.csv) retains all576slots;
[witnesses](sensor-loading-witnesses.csv) retains972positive alternatives and
[sensor-fact diagnostics](sensor-loading-facts.csv) retains all1,728slots,
including432null entries associated with repeated cooling. The
[analysis](sensor-loading-analysis.json) records exact values and display bounds.

Native15-test suites pass in both runtimes. Native84pilot and672main slots
replay, analyses/export readbacks and FND checks pass. The native verifier's
analytic checks and720reported Decimal intervals per stage pass. Its main
30passed,6failed and27indeterminate claim dispositions remain unchanged,
along with earlier single-/paired-condition ambiguities and all first outcomes.
The [verification receipt](sensor-loading-verification.json) records source and
workspace preservation.

[NIST SP250-91, section1.4.1](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.250-91.pdf)
provides context on installed thermometer response and composite thermal
behavior. No cryogenic coefficient, response time or calibration observation
was imported. The next scientific requirement is independent characterization
of sensor capacity, coupling, readout/heat gain and cooling under compatible
conditions, then physical observations and uncertainty-aware held-out inference.
Unknown initial states, extra sensor modes, lead losses, time-varying cooling
and feedback remain outside these exact transfer certificates.

Storage Guard remains below its reserve. Only bounded in-place stdlib work used
existing runtimes; no installation, copied source export, fresh-install proof,
hardware, publication or recovered-laptop merge occurred. The wider research
goal remains active.
