# Uniform positive-noise boxes for the thermal inverse

Last updated: 2026-11-21

Status: first serial capture, independent audit, both complete runtime replays,
artifact checks and readbacks **PASS**. The
[verification receipt](noise-radius-verification.json) records the numerical
and preservation checks. Physical validation and fresh installation remain
open. This advances the active portfolio goal.

The [frozen successor](../../../../successors/noise-radius-v1/README.md) asks
whether seven unchanged calibrated readings can bound all six positive thermal
parameters under strictly positive readout error. The
[study](../../../../successors/noise-radius-v1/results/study.json) and
[independent audit](../../../../successors/noise-radius-v1/results/audit.json)
retain all 1,328 exposed source cards. Every card has a sufficient positive
uniform error radius; none reaches the unresolved search cap.

| Quantity | Complete first-capture result |
| --- | --- |
| Seven-reading source cards reused | 1,328 |
| Uniform-radius searches / accepted boxes | 1,328 / 1,328 |
| Complete radius trials retained | 19,866 |
| Radius form | epsilon = 1e-7 * 2^-n K |
| Selected halving exponents | 59 through 104 |
| Approximate minimum / maximum sufficient radius | 4.93038e-39 / 1.73472e-25 K |
| Uniform relative diameter of each parameter interval | at most 1% |
| Fixed 1e-7 K / fixed 1e-4 K unresolved roles | 1,328 / 1,328 |
| Independent linear supersolution checks | 2,656 |
| Accepted radius root families wider than 2^-112 | 3,984 of 3,984 |
| Accepted radius certificates with a naive determinant interval crossing zero | 0 |

The exact fractions and outward decimal displays are in the
[analysis](noise-radius-analysis.json). The
[radius table](noise-radius-radii.csv) retains every selected radius, trial
count and adjacent larger attempted outcome. The
[parameter table](noise-radius-parameters.csv) gives all 7,968 capacity/conductance
intervals with units. The [fixed-budget table](noise-radius-fixed-budgets.csv)
retains all 2,656 old/new status comparisons. These three tables contain 11,952
data rows and 83,664 cells; the complete scientific tape retains every compact
trial hash and full accepted certificate.

For an ideal response Y* in a retained source box, any observed center Z with
componentwise error at most epsilon, and any positive candidate fitting Z with
the same error budget, the candidate readings differ from Y* by at most 2epsilon.
The blind inverse encloses this entire doubled box. Each positive parameter
interval [L,H] satisfies (H-L)/L <= 1/100, so every compatible candidate and the
synthetic truth lie in a common componentwise 1% diameter box. No source
parameter enters inversion, search acceptance or the width predicate; truth
membership is checked after acceptance. The
[derivation and assumptions](../../../../successors/noise-radius-v1/reference.md)
state the argument explicitly.

Verified preconditioned linear systems replace the old determinant divisions,
and robust sign-separated root families may remain wider than a point-sized
refinement target. Every accepted source radius uses such wider root families.
The separate near-singular T2 control demonstrates a preconditioned certificate
despite a naive determinant interval crossing zero; zero accepted radius cases
in this source census exhibit that diagnostic. No ablation isolates the
contribution of each method change. Both authored fixed positive-error budgets
still fail the new contraction check; these are numerical refusals, not physical
impossibility proofs.

The auditor imports neither the new inverse nor its search. It checks exact
adjugate preconditioners and rational interval supersolutions, robust endpoint
signs, independent scalar exponential bounds, transfer reconstruction and all six
parameter intervals. It shares Fraction, 320 bit interval primitives, the written
algebra and old source boxes. It reopens the parent's 9,296 signed forward
reading containments; no new forward synthesis or measurements are claimed.
Search/refusal hashes require exact primary replay and are not independent
nonexistence proofs.

The [negative checks](noise-radius-negative.json) reject 22 targeted changes to
linear/root/parameter certificates, search traces and unsupported report claims.
The [FND receipt](noise-radius-fnd.json) binds seven derived artifacts, with 21
structured payload/producer/unit refusals and three source-graph refusals.
[Lineage](noise-radius-lineage.json) reopens old/new tape, source study and shared
arithmetic hashes without copying or changing their owning repositories.
The 19 frozen controls and two invented spawned-worker controls pass per runtime;
the [nine native checks](noise-radius-native.json) retain 15 units/runtime,
84 pilot / 672 main slots, 12 FND envelopes and the original 30 passed / 6 failed /
27 indeterminate main claims. The full [Python 3.11 replay](noise-radius-parallel311.json)
and [Python 3.12 replay](noise-radius-parallel312.json) each recompute every card
and trial, match the complete canonical tape/report, and reproduce the
independent audit. Scheduling uses two spawned local workers per runtime and
the unchanged frozen functions. These are replays of the exposed cohort,
not new independent observations or confirmatory cases.

These extremely small sufficient radii describe this conservative certificate.
They do not establish maximal true noise tolerance, minimum physical sensor
precision, statistical coverage or noisy point uniqueness. Each source-centered
box covers its continuous compatible family; this is not one uniform conditioning
bound over the entire positive parameter domain. Actual heat/readout/time gains,
zero physical initial rises, ambient stability, constant coefficients, placement
and installed topology remain assumptions. Unknown gains, extra modes, finite
heater bandwidth, initial-state uncertainty and physical validation remain open.
All old zero-error inverses, positive-error refusals, alias roles and native
outcomes remain unchanged. Source export/fresh installation remains storage-
gated. There is no downstream admission, hardware operation, publication,
operating authority or recovered-laptop merge.
