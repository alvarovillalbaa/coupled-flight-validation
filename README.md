# coupled-flight-validation

<!-- project-family:start -->
> **Project family:** [Engineering Research](https://github.com/alvarovillalbaa#engineering-research) · **Area:** Aerospace
<!-- project-family:end -->

Use the [source register](SOURCES.md) for new work. Run `python3 -B successors/source-layout-v2/study.py replay` to check the [version 2 study](successors/source-layout-v2/README.md). Before running historical commands below, [stage the published layout](docs/runbooks/frozen-replay.md). Commands that need Git use the pinned revision in the guide.

## Field studies

- [AE-06 · Does the aircraft mass result transfer?](studies/AE-06/README.md)

Last updated: 2026-12-03

Use the [portable export launcher](tools/README.md) to replay archived
verification commands on systems with a different temporary directory.

A bounded slope from four early readings lowers the matched-condition
240 s mean worst-case error from 0.480 to 0.453 K under independent
±0.05 K issue errors. Its possible underprediction count beyond 0.25 K
increases from 61 to 63 traces compared with the fixed modal average.
[Findings](docs/results/2026/12-03/stanford-thermal-rate-findings.md) ·
[Verification](docs/results/2026/12-03/stanford-thermal-rate-verification.json)

At 240 seconds, the matched-condition fixed average has 0.226 K
mean error on the archived temperatures. A common ±0.05 K issue
bias raises the per-trace worst-case mean to 0.276 K. Independent
errors of the same size raise it to 0.480 K.
[Findings](docs/results/2026/12-03/stanford-thermal-prefix-error-findings.md) ·
[Verification](docs/results/2026/12-03/stanford-thermal-prefix-error-verification.json)

At 240 seconds, the Stanford two-mode forecast rises from 0.254 K
mean error with matched donor conditions to 0.503 K when the donor
chamber and discharge rates differ. Pooling the five other conditions
gives 0.395 K for the fixed average of one and two modes.
[Findings](docs/results/2026/12-03/stanford-thermal-transfer-findings.md) ·
[Verification](docs/results/2026/12-03/stanford-thermal-transfer-verification.json)

At 240 seconds, a fixed average of one- and two-mode
Stanford forecasts lowers mean error to 0.226 K on held-out
cells. A horizon-specific weight learned from the other cells
gives 0.253 K and leads the fixed average at 120 and 150 seconds.
[Findings](docs/results/2026/12-03/stanford-thermal-blend-findings.md) ·
[Verification](docs/results/2026/12-03/stanford-thermal-blend-verification.json)

For held-out Stanford cells, a second thermal mode lowers
mean forecast error from 0.153 to 0.072 K at 120 seconds.
At 240 seconds it raises error from 0.243 to 0.254 K and
improves eight of eighteen model, chamber and rate groups.
[Findings](docs/results/2026/12-03/stanford-thermal-forecast-findings.md) ·
[Verification](docs/results/2026/12-03/stanford-thermal-forecast-verification.json)

Two signed decay modes fit all 18 Stanford traces that
exclude the single-state model at ±0.25 K. Seventeen of
those traces also exclude any mixture of same-sign modes.
The study imports the same 108 EN-02 grids derived from
measured surface temperatures.
[Findings](docs/results/2026/12-03/stanford-thermal-modes-findings.md) ·
[Verification](docs/results/2026/12-03/stanford-thermal-modes-verification.json)

Opposite-sign trials of the same heat schedule separate 565 of 775
modeled core-capacity pairs at ±100 nK under a shared quadratic or
cubic sensor bias. An arbitrary reset offset leaves those separations
intact and drops the best immediate-reset cubic precision boundary
across the 775 pairs from 8.351 to 4.849 nK.
[Study](successors/thermal-reversed-readout-v1/README.md) ·
[Findings](docs/results/2026/12-02/thermal-reversed-readout-findings.md) ·
[Verification](docs/results/2026/12-02/thermal-reversed-readout-verification.json)

Across 224 synthetic vertical cases, the first tracking RMSE increase
above 5 m occurs at 5 s on the integer command-delay grid. At 8 s, FIFO
exceeds that threshold in 116 cases and local neutral in 148. Local
neutral clears all queued climb requests during fallback. Every method
completes the same 133 cases under the native rule.
[Study](successors/command-delay-v1.1/README.md) ·
[Findings](docs/results/2026/12-02/command-delay-findings.md) ·
[Verification](docs/results/2026/12-02/command-delay-verification.json)

Across the 775 previously separable core-capacity pairs, one fixed
heat schedule separates 562 at ±100 nK and two separate 684. That
coverage holds for both quadratic and cubic drift. With two fixed
trials, the uniform critical error halfwidth across all 775 pairs
is approximately 54.878 nK or 55.008 nK, respectively.
[Study](successors/thermal-common-readout-v1/README.md) ·
[Findings](docs/results/2026/12-02/thermal-common-readout-findings.md) ·
[Verification](docs/results/2026/12-02/thermal-common-readout-verification.json)

Four or five balanced heat blocks retain the 775 separable
core-capacity pairs under quadratic or cubic sensor drift.
The latest respective witnesses finish at 29,704 and 37,130 s.
Searching all block polarities gives the same completion
times as alternating signs on the tested wait grid.
[Study](successors/thermal-polynomial-drift-v1/README.md) ·
[Findings](docs/results/2026/12-02/thermal-polynomial-drift-findings.md) ·
[Verification](docs/results/2026/12-02/thermal-polynomial-drift-verification.json)

Three balanced heat blocks preserve all 775 separable modeled
core-capacity pairs with arbitrary linear sensor drift. The latest
attaining three-read witness finishes at 22,278 s. At ±0.036 µK/h
drift per hypothesis, 286 of the archived two-read witnesses
still separate their modeled pairs.
[Study](successors/thermal-affine-drift-v1/README.md) ·
[Findings](docs/results/2026/12-02/thermal-affine-drift-findings.md) ·
[Verification](docs/results/2026/12-02/thermal-affine-drift-verification.json)

With an unknown constant sensor offset, an equilibrium reference
and one balanced excitation distinguish 467 modeled core-capacity
pairs. Two opposite balanced excitations with continuous thermal
state retain all 775 pairs that the calibrated terminal read
can distinguish.
[Findings](docs/results/2026/12-02/thermal-offset-cancellation-findings.md) ·
[Verification](docs/results/2026/12-02/thermal-offset-cancellation-verification.json)

The [balanced timing successor](successors/balanced-heat-timing-v1/README.md)
encloses the first separating time to one second for all 775 core-capacity
pairs that can separate at 1 mW and 10⁻⁷ K reading error with zero net sensor
heat. The latest threshold lies between 7,425 and 7,426 s. Among those pairs,
128 separate by 600 s and 770 by 4,800 s.
[Findings](docs/results/2026/11-28/balanced-heat-timing-findings.md) ·
[Verification](docs/results/2026/11-28/balanced-heat-timing-verification.json)

With zero net sensor-port heat at the terminal read, all 775
previously separable core-capacity pairs keep explicit witnesses.
At 1 mW and 10⁻⁷ K error, 762 separate by 9,600 s and all 775 by
12,813.5 s within the authored thermal model.
[Study](successors/balanced-sensor-heat-v1/README.md) ·
[Findings](docs/results/2026/11-27/balanced-sensor-heat-findings.md) ·
[Verification](docs/results/2026/11-27/balanced-sensor-heat-verification.json)

The [core-capacity successor](successors/core-capacity-peak-v1/README.md)
resolves all 357 previous open pairs at 1 mW and 10⁻⁷ K reading error.
Of the full 1,328 cards, 775 pairs have finite separation with signed
heat and 553 remain ambiguous at any duration. The 775 first separating
times each have a one-second enclosure.
[Findings](docs/results/2026/11-25/core-capacity-peak-findings.md) ·
[Verification](docs/results/2026/11-25/core-capacity-peak-verification.json)

The [long-horizon successor](successors/long-horizon-thermal-v1/README.md)
brackets the first bath-conductance pair separation to one second
on all 1,328 cards at 1 mW and 10⁻⁷ K reading error. At 10⁻⁴ K,
both single-coordinate alternatives remain ambiguous for any finite
duration at the same peak. [Findings](docs/results/2026/11-25/long-horizon-thermal-findings.md) ·
[Verification](docs/results/2026/11-25/long-horizon-thermal-verification.json)

The [bounded excitation successor](successors/excitation-obstruction-v1/README.md)
extends both local obstructions to any signed sensor waveform with
the same peak and horizon, including finite adaptive sampling. All
1,328 cards remain ambiguous at 1 mW over six seconds and both
inherited reading-error budgets. Exact peak, absolute heat and
duration inequalities bound when each witness still applies.
[Findings](docs/results/2026/11-24/excitation-obstruction-findings.md)

The [single-parameter obstruction study](successors/local-thermal-obstruction-v1/README.md)
finds a common observation for every one of the 1,328 thermal cards at
10⁻⁷ K error per reading. Increasing either core heat capacity or bath
conductance by 1.01 % suffices independently, with the other five parameters
fixed. Both directions cover the 480 cards previously unrefuted by common
scaling. The [findings](docs/results/2026/11-24/local-thermal-obstruction-findings.md)
give the exact witness construction and its scope. The
[verification receipt](SOURCES.md#local-thermal-obstruction-verification)
records the full replays and source lineage.

The [finite-error obstruction study](successors/scale-obstruction-v1/README.md)
now supplies explicit alternative models and common reading centers that rule
out a uniform 1 % relative parameter-box diameter for 848/1,328 cards at
1e-7 K error and all 1,328 at 1e-4 K. Its
[findings](docs/results/2026/11-22/scale-obstruction-findings.md) preserve the
480 roles unrefuted by common scaling, all old sufficient radii and ideal
uniqueness. The bound is necessary in one parameter direction, without a
point-estimation or maximal-noise-tolerance claim. Both complete runtime
replays, separate audits and original checks pass. The
[owner receipt](SOURCES.md#scale-obstruction-verification)
records the boundary; physical calibration remains open.

The [positive-noise inverse](successors/noise-radius-v1/README.md) has passed
its first capture and independent audit: all 1,328 cards have a sufficient positive
reading-error radius giving a uniform 1% relative parameter-box diameter.
The [findings](docs/results/2026/11-21/noise-radius-findings.md) distinguish these
conservative certificates from physical sensor requirements. Both authored
fixed-error comparisons still refuse every card. Complete cross-runtime replays,
their independent audits and artifact/readback checks pass. The
[verification receipt](SOURCES.md#noise-radius-verification)
records the numerical and preservation boundary; physical calibration and
source export/fresh installation remain open.

The [finite thermal inverse](successors/finite-thermal-inverse-v1/README.md)
establishes that one calibrated sensor-heat step and seven uniform exact sensor
readings identify every positive model in the known three-node topology. Its
[findings](docs/results/2026/11-21/finite-thermal-inverse-findings.md) retain
all1328 error-zero numerical inverses and both1328-card positive-error refusals.
At authored1e-7/1e-4K point-error half-widths,1068/432of1224nontrivial old
pairs still separate,while the interval moment inverse certifies none. This
distinguishes exact model uniqueness,pair discrimination and numerical recovery.
Known heat/gains,initial state and fixed topology remain essential;physical
calibration,extra modes and native admission remain open.

The [finite sensor-heat successor](successors/finite-sensor-heat-v1/README.md)
now retains all1944 old witness roles through fixed finite readings and authored
temperature-error boxes. Its [findings](docs/results/2026/11-20/finite-sensor-heat-findings.md)
show that1mW/±0.0001K separates108/1224 nontrivial pairs at1s and840 at100s;
10mW reaches1128 at10000s. All720 identity controls remain separate. Independent
uniformization/signed-matrix enclosures qualify69984 decisions,without physical
noise/heat calibration or a global finite-sample inverse. Old complete-transfer,
unknown-gain and finite-ramp results remain unchanged.

The [two-heat-input successor](successors/dual-heating-v1/README.md) adds a
calibrated sensor heat input to the loaded three-node network. Its
[findings](docs/results/2026/11-20/dual-heating-findings.md) give a global positive-
model inverse from two full absolute transfers at one cooling setting, retaining
all 576 source cases / 1,152 setting roles. The inverse receives only transfer
coefficients, including no source capacity split or independent cooling fact.
Unknown common heat gain still permits an absolute scaling family when no
independent thermal reference is supplied. All old ambiguity and finite-ramp
noise conclusions remain. This is exact structural analysis, without a finite
noisy experiment, physical calibration or hardware qualification.

The [finite-ramp readout study](successors/finite-ramp-readout-v1/README.md)
now replaces ideal cooling jumps with three finite ramps and five temperature
readings. Its [findings](docs/results/2026/11-19/ramp-readout-findings.md) retain
all 6,912 scenarios: every positive-heat twin pair has distinct ideal readings,
but only 195/648 to 156/648 remain disjoint under an authored 0.0001 K point
error box as ramp duration increases. Directed state bounds, separate scalar
calculations and four exact phase replays pass. These are conditional design
sensitivities, not calibrated sensor/actuator specifications or physical identification.

The [within-test cooling study](successors/cooling-switch-v1/README.md)
now distinguishes constant-transfer ambiguity from known time-varying cooling.
Its [findings](docs/results/2026/11-19/cooling-switch-findings.md) retain all
2,304 switch slots: 648 distinguish unequal-time endpoint twins, 216 preserve
the equal-time open continuum, and zero-heat/no-change controls remain explicit.
Exact state derivatives, independent scalar recurrence and four phase replays
pass. Ideal curvature jumps are not measured sensor resolution; physical
cooling dynamics, noise, initialization and full-feedback admission remain open.

The [heat-loading sensor study](successors/sensor-loading-v1/README.md) changes
the nonloading topology explicitly. Its
[576-case findings](docs/results/2026/11-19/sensor-loading-findings.md) retain
324 endpoint-reversed candidate pairs, 108 continuous families and144repeated-
cooling controls. Identical sensor transfers can hide different core responses.
Knowing the branch ratio or capacity alone is insufficient in some families;
independently known sensor capacity and coupling resolve the registered cases.
Exact determinant checks and four replays qualify this authored model, without
physical identification or full-feedback equivalence. Older results stay intact.

The [paired-cooling inverse](successors/paired-cooling-v1/README.md) now separates
both thermal capacities, conductance and unknown sensor time without a fixed
capacity split, under two known distinct cooling conditions and exact transfers.
Its [224-case findings](docs/results/2026/11-19/paired-cooling-findings.md) retain
42 unique recoveries, 14 uninformative repeated conditions and 168 exact-model
coefficient refusals. A 1% cooling change has difference amplification 201;
this is an algebraic certificate, not a noisy-data calibration estimator.
No physical parameters or full-feedback equivalence are established. The
[verification receipt](docs/results/2026/11-19/paired-cooling-verification.json)
binds independent exact checks and preserves all earlier ambiguities and failures.

The [sensor-response successor](successors/sensor-lag-identifiability-v1/README.md)
adds a nonloading first-order temperature readout. Its
[findings](docs/results/2026/11-19/sensor-lag-findings.md) construct six distinct
capacity/conductance/time-constant triples with an identical measured transfer
in one authored example. Exact independent knowledge of the sensor time
constant still leaves two thermal candidates. All 18 inverse slots, including
four negatives and two duplicate references, are retained. Independent analytic
checks cover 108 numerical solves; no physical calibration or full aircraft
simulator equivalence follows.

The [thermal identification study](successors/surface-identifiability-v1/README.md)
constructs 17 distinct capacity/conductance pairs with identical surface response
under known prescribed heat and constant convection, plus two fold controls.
Its [findings](docs/results/2026/11-18/surface-identifiability-findings.md) quantify
what a core channel or a second independently known cooling condition adds,
including near-fold sensitivity. The 684 solves and independent analytic checks
do not establish physical calibration or full simulator equivalence. All original
studies and source remain unchanged. Reproduce the descriptive table with
`python3 -B tools/analyze_surface_identifiability.py --check`.

The additive [bounded observation comparison v2](successors/bounded-observation-v2/README.md)
retains non-identifiable clock offsets and conservative discrepancy bounds,
while withholding physical validation from caller evidence labels. Its authored
counterexamples and API are separate from the frozen 0.1.0 studies below.

AE-06 v0.1.0 is an offline validation workbench for an authored electric
aircraft proxy. It verifies equations, compares coupled models, diagnoses
interaction errors and emits claim-level credibility dossiers. **Verified /
cross-compared but not physically validated.** No aircraft observations were
available in the supplied source package; the measurement plan remains explicit.

Python 3.11+ standard library; no install, server or credentials needed:

```sh
PYTHONPATH=src python3.12 -m coupled_flight simulate --scenario examples/scenario.json --model model_cards/electric-vertical-v1.json --graph examples/graph.json
PYTHONPATH=src python3.12 -m coupled_flight compare --prediction examples/prediction.json --observation examples/observation.json --allowed-error-m 0.3
```

The second command demonstrates synchronization and uncertainty with an authored
linear fixture. It supplies no physical evidence. All CLI inputs are local files;
bad contracts exit 2. Python APIs are `simulate`, `import_artifact`,
`compare_observations` and `assess_use` in `src/coupled_flight/`.

Read [model and signal semantics](docs/references/model.md), the
[frozen main protocol](experiments/main-protocol.json),
[acceptance evidence](docs/references/acceptance.md),
[thesis](reports/thesis.md), [measurement plan](validation/measurement-plan.md),
and [release status](docs/release-status.json). Full run ledgers retain all
attempts; reports preserve failed and indeterminate comparisons.

Use the [public replay tool](tools/README.md#public-research-replay) in a current checkout. For the original pilot and main commands below, first [export the frozen revision](docs/runbooks/frozen-replay.md). Run Git checks in a checkout.

```sh
PYTHONPATH=src python3.12 -m unittest discover -s tests/unit
PYTHONPATH=src python3.12 scripts/study.py replay pilot
PYTHONPATH=src python3.12 scripts/study.py replay main
PYTHONPATH=src python3.12 scripts/analyze.py pilot --check
PYTHONPATH=src python3.12 scripts/analyze.py main --check
PYTHONPATH=src python3.12 scripts/export.py --check
PYTHONPATH=src python3.12 scripts/verify.py
PYTHONPATH=src python3.12 scripts/source_export.py
git diff --check
```

Optional full FND-01 schema/bundle validation uses an existing compatible
environment and the separately supplied `research-contracts` source checkout:

```sh
PYTHONPATH=src EXISTING_PYTHON scripts/check_contracts.py --contracts-repo ../research-contracts
```

Replace `EXISTING_PYTHON` with a Python interpreter that already has FND-01's
locked validation dependencies. The workbench runtime and replay do not import
that package. No dependency installation was performed for this release.

New studies use `study.py prepare STAGE`, then commit their inputs/source,
`freeze STAGE`, `run STAGE` and `analyze.py STAGE`. The shipped pilot/main files
are immutable; corrections require new protocol versions and preserved ledgers.
Only this bounded spec is implemented. Optional sibling producers hand off
versioned files; no sibling package or service is required.

No redistribution license is assigned. Authored fixtures permit private
research/replay; external rights remain with their sources. There is no hosted
service, hardware integration, flight control or certification credit.

[References](REFERENCES.md) · [Sources](SOURCES.md) · [Evidence limits](GAPS.md)
