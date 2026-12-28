# A complete thermal inverse from seven finite sensor readings

Version `ae06/finite-thermal-inverse/1.0.0`,2026-11-21. The
[derivation](../../../../successors/finite-thermal-inverse-v1/reference.md),
[protocol](../../../../successors/finite-thermal-inverse-v1/protocol.json),
[study](../../../../successors/finite-thermal-inverse-v1/results/study.json),
[audit](../../../../successors/finite-thermal-inverse-v1/results/audit.json) and
[verification](finite-thermal-inverse-verification.json) define the boundary.

In the known positive core/surface/sensor model, one calibrated sensor-heat
step and seven exact equally spaced sensor readings globally determine all
six capacities/conductances. This holds for any positive sampling interval,
not just the authored numerical grid. It strengthens the earlier finite-pair
discrimination result into an ideal finite-sample inverse. It also shows that
the previous two complete transfers were sufficient without being necessary:
the collocated sensor transfer alone determines this particular topology.

## Why finitely many readings suffice

The symmetric capacity-normalized stiffness matrix is positive definite and
irreducible tridiagonal. Its three distinct positive rates have strictly positive
collocated sensor residues. Thus six increments of seven step readings are
six moments of three distinct atoms z_i=exp(-lambda_i Delta) in(0,1), with
positive weights. Their3x3Hankel determinant is a positive weighted squared
Vandermonde determinant. An annihilating cubic recovers the atoms, a Vandermonde
solve recovers weights, and logarithms recover continuous-time rates/residues.
No temperature derivatives, complete-time curve or infinite-time sample replaces
the seven readings. The [local proof](../../../../successors/finite-thermal-inverse-v1/reference.md)
then gives an explicit continued-fraction inverse from that one transfer to
Cc,Cs,Cm,k,g,h, invariant to common numerator/denominator normalization.

The blind numerical function receives only seven reading intervals, known
actual heat, spacing and an error half-width. Forward simulation uses old
parameters; checking that the returned parameter boxes contain them happens
only after inversion. Source parameters, eigenvalues, total capacities, core
transfer normalization and independent cooling facts do not guide inversion.

## Complete registered numerical outcomes

All1328 error-zero inverses return certified conditional enclosures containing
all7968 source parameters. The widest parameter interval relative to its source
value is less than5.435e-21. This small number measures computation in authored
models, not physical parameter accuracy. All2656 positive-error inverse roles
remain NUMERICALLY_UNRESOLVED because the registered interval evaluation cannot
certify a strictly positive Hankel determinant. The determinant interval contains
zero; this does not say that the physical network's exact determinant is zero.
Interval dependency and this particular moment algorithm can be conservative.
No tolerances or precision were tuned after seeing these outcomes.

The retained old nontrivial pairs give a different diagnostic:

| Independent point-error half-width | Disjoint pairs /1224 | Overlapping pairs /1224 | Inverse certificates /1328 |
| --- | ---: | ---: | ---: |
| 0K | 1224 | 0 | 1328 |
| 1e-7K | 1068 | 156 | 0 |
| 1e-4K | 432 | 792 | 0 |

All720 identity controls overlap at every budget; no pair decision has unresolved
arithmetic. For each nontrivial overlapping pair, two different positive parameter
tuples can fit a common seven-reading vector within the independent boxes.
Disjointness of one old pair does not establish uniqueness against every other
positive network. Conversely a numerical inverse refusal is not a proof that
every pair or every parameter direction is unresolvable at that budget.

For the first parent-ordered card, Cc=450,Cs=1350,Cm=4.5J/K and
k=6,g=0.12,h=5.6W/K, the seven sensor rises are approximately
0,0.000219286,0.000432801,0.000640699,0.000843128,0.001040233,0.001232152K.
The error-zero inverse encloses all six parameters with maximum relative width
about4.271e-23. These rounded readings are descriptive only: feeding the printed
decimals back into the inverse would discard the certified input precision.
The full exact observation and parameter intervals are retained in the proof.
This exposed-case illustration is not a new validation specimen.

The independent auditor contains all9296 scalar sample intervals, checks1328
inverse certificates including scalar-exponential validation of logarithmic rates,
rebuilds5832 pair/budget decisions, and verifies3984 exact transfer inversions
including common numerator/denominator scale controls. It imports neither the
new forward solver nor the blind inverse. Shared Fraction, interval primitives,
written algebra and old source cards remain explicit dependencies; no separate
arithmetic library or formal proof assistant is claimed.

The [proof tape](../../../../successors/finite-thermal-inverse-v1/results/tape.json.gz)
retains25152917 canonical/4756408 compressed bytes. Six CSV tables retain28238
rows/183806 cells: [observations](finite-thermal-inverse-observations.csv.gz),
[all inverse outcomes](finite-thermal-inverse-inversions.csv.gz),
[certified parameter boxes](finite-thermal-inverse-parameters.csv.gz),
[all source views](finite-thermal-inverse-views.csv),
[all pair/budget decisions](finite-thermal-inverse-pairs.csv.gz) and
[complete groups](finite-thermal-inverse-groups.csv). Logical and container
identities are separate in the [analysis](finite-thermal-inverse-analysis.json).

## Assumptions that remain essential

The theorem requires known topology, collocated input/output placement, actual
heat, calibrated clock/readout gain, constant coefficients/cooling/ambient and
zero physical initial temperature rises. An unknown constant additive readout
offset cancels in increments. An unknown physical initial state does not:
two different networks sharing g,h can both start at the same post-step steady
state, producing identical constant readings and a rank-zero Hankel matrix.
The previous unmetered heat/gain scaling family remains unchanged.

Global exact uniqueness supplies no uniform stability across all positive
networks. Small modal weights, nearly merged rates and sampled atoms approaching
0 or1 make the moment problem ill-conditioned. A computational certificate
encloses every matching positive network under the declared assumptions; it
does not assert noisy point uniqueness or existence for every noisy vector.
Numerical refusal means that the registered arithmetic/algorithm cannot certify
the inverse, not that ideal identification is mathematically impossible.

All1328 parameter cards,1152 source-setting views and1944 pair/control roles
come from the already exposed cohort. These are reused mathematical cases with
duplicate roles, not new independent specimens or measurements. The protocol
fixes1mW, seven times0..6s and independent point-error half-widths0,1e-7,1e-4K.
There is no timing/amplitude optimization or claim of real sensor resolution.

No physical parameter calibration, correlated-error qualification, extra-mode
robustness, native admission, aircraft validation, hardware action, publication,
operating authority or recovered-laptop merge follows. The next experimental
prerequisite remains independent evidence for actual heat, input/readout node,
clock/readout/ambient calibration, initialization and unchanged installed topology.
Source export and fresh installation remain subject to the Storage Guard.

## Verification and preserved boundaries

Fourteen authored controls pass per interpreter. Four exact study/audit replays
pass Python3.11.16/3.12.14, with identical canonical outcomes. Eight complete-
report integrity corruptions are refused by the externally pinned report hash;
six additional corruptions are refused by actual inverse-certificate domain
checks. These are different checks, not fourteen independent full-matrix audits.
Seven derived FND-01 artifacts pass21 generic and three transitive tape-binding
refusals. Complete CSV/analysis readbacks pass both interpreters.

Nine separate native commands preserve15 units per interpreter,84 pilot/672
main slots,12 FND envelopes and the30 passed/6 failed/27 indeterminate main
claims. Maximum native analytic error remains below1.89e-15. The new model
result does not revise any of those old claims. The
[workspace closure](../../../../../docs/results/2026/11-21/finite-thermal-inverse-verification.json)
requires375 older owner files unchanged by hash,bytes and nanosecond timestamp,
12 frozen files intact,and23 sibling statuses/96 Git identity fields unchanged.
Only the owner README and two workspace navigation files are allowed older-file
edits. Local closure is not GitHub publication or fresh-install proof.
