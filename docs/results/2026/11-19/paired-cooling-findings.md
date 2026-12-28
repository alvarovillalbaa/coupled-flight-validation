# Two known cooling conditions separate thermal and readout parameters

For the stated positive two-store thermal model with a shared unit-gain,
nonloading first-order readout, two distinct known cooling conditions give a
unique exact inverse for both capacities, internal conductance and sensor
time constant. No fixed capacity split is needed. All 42 clean paired fixtures
recover their four authored parameters exactly, including six repeated-factor
controls. This is conditional algebraic identification, not physical calibration.

The [protocol](../../../../successors/paired-cooling-v1/protocol.json),
[inputs](../../../../successors/paired-cooling-v1/inputs.json),
[derivation](../../../../successors/paired-cooling-v1/reference.md),
[first capture](../../../../successors/paired-cooling-v1/results/study.json) and
[independent audit](../../../../successors/paired-cooling-v1/results/audit.json)
own the scientific evidence. The [analysis](paired-cooling-analysis.json) and
[verification receipt](paired-cooling-verification.json) bind every table,
check and preserved source. The local freeze precedes the 224-case matrix;
it is not external preregistration or a new empirical holdout.

## What the second condition adds

Let Cc,Cs,g,tau be positive core/surface capacities, conductance and readout
time. All heat enters the core, convection h acts at the surface, initial
rises are zero and the readout extracts no heat. Set C=Cc+Cs, k=Cc/g and
A=Cc*Cs/g. The prescribed-heat/readout transfer has constant numerator one:

```
H_h(s) = 1/P_h(s)
P_h(s) = (1+tau*s)*(A*s²+(C+h*k)*s+h).
```

The two experiments keep Cc,Cs,g,tau and the known heat/readout normalization
fixed. h is independently established, or equivalently known from calibrated
DC information under this exact unit-gain model; an airflow command is not h.
Knowing the full exact transfer is an ideal data premise, not a claim about
what a finite noisy temperature trace reveals.

For distinct h, construct Q=(P2-P1)/(h2-h1) and R=(P1-h1*Q)/s.
They factor as (1+tau*s)*(1+k*s) and (1+tau*s)*(C+A*s).
Their non-probe factors differ because A-C*k=-Cc²/g<0. The sole common
normalized linear factor identifies tau; C,k,A then identify Cs=A/k,
Cc=C-Cs and g=Cc/k. Repeated factors in Q or R do not create a second common
factor. Complete positive reconstruction of both transfers is required.

The earlier [single-condition ambiguity](sensor-lag-findings.md) and
[surface study](../11-18/surface-identifiability-findings.md) retain their
original assumptions and outcomes. This intervention changes the information
available; it does not reinterpret the old multiple candidates as errors.

## Every clean, repeated and perturbed pair remains

Four authored capacity fractions, three conductance/time anchors and two
repeated-factor controls give 14 systems. The capacity fraction is known only
to the fixture generator; it is never an inverse input. Within each distinct-h
ratio, 14 clean pairs and 56 independently perturbed pairs are retained.

| h2/h1 | Cases | Exact model unique | Same condition uninformative | Outside exact shared model | Difference amplification |
| --- | --- | --- | --- | --- | --- |
| 1/2 | 70 | 14 | 0 | 56 | 3 |
| 2 | 70 | 14 | 0 | 56 | 3 |
| 101/100 | 70 | 14 | 0 | 56 | 201 |
| 1 | 14 | 0 | 14 | 0 | unavailable |

The repeated-condition rows retain null parameters and certificates. The
168 perturbations change only the second cubic coefficient by relative
plus/minus 1e-6 or 1e-3. That coefficient must be the same tau*A in a shared
exact system, so these fixtures are correctly refused by this exact-model
certificate. They are not new measurements and their refusal does not show
that a physical system with noisy observations has no parameters. No tolerance
was tuned after observing those refusals.

The [224-case table](paired-cooling-cases.csv),
[42 exact inverse certificates](paired-cooling-inverses.csv) and
[four-row summary](paired-cooling-summary.csv) keep authored parameters separate
from recovered values. Refused/uninformative estimates stay empty in the tables
and null in the raw report; they are not replaced by the generator's truth.

## Worked exact inverse and sensitivity limits

For the authored example Cc=1080 J/K, Cs=720 J/K, g=12 W/K and tau=100 s,
the cooling pair is 28/5 and 56/5 W/K. Its ascending-power denominator
coefficients are

```
P1 = [28/5, 2864, 295200, 6480000]
P2 = [56/5, 3928, 345600, 6480000]
Q  = [1, 190, 9000]       = (1+100s)*(1+90s)
R  = [1800,244800,6480000] = (1+100s)*(1800+64800s).
```

The common factor gives tau=100. Then k=90, A=64800, Cs=720, Cc=1080 and
g=12. The source split 3/5 is recovered, not supplied. The independent formula
uses B=R_linear-C*Q_linear=-97200 and
tau=(P_cubic-C*Q_quadratic)/B; it reaches the same parameters without a GCD.

Exact identifiability is not numerical robustness. The difference quotient's
scalar (h1+h2)/abs(h2-h1) rises from 3 to 201 when the intervention shrinks to
1%. Additional tau-subtraction indicators are retained; the largest denominator
indicator in this matrix is 1301/3. These are coefficient-operation diagnostics,
not a full inverse condition number, a sensor accuracy requirement, physical
uncertainty coverage or a confidence interval. Approximate GCD and uncertainty-aware
calibration remain separate work, with no noisy-data parameter fit claimed here.

## Verification and scope

The primary uses exact rational polynomial Euclidean division. The independent
implementation imports no primary inverse, polynomial or design module. It
builds the forward denominator from the exact 3x3 state-equation determinant
and uses an explicit coefficient-elimination inverse. It checks 448 source
determinants, 1,792 authored coefficient entries, 42 four-parameter inverses,
84 linear-factor divisions, 336 roundtrip coefficients, 42 nondegeneracy
certificates and 126 amplification diagnostics. All 14 duplicate and 168
perturbation outcomes are checked. The written equations and authored inputs
are shared; this is not a formal proof assistant or independent physical validation.

Twenty-seven exposed T2 controls pass in each Python 3.11/3.12 runtime. Four
byte-exact primary/audit replays pass. Twelve complete-report corruptions are
refused by the independent numerical verifier. Six FND envelopes pass raw
integrity and structure checks and reject 18 mutations; FND does not validate
thermal physics or measurement coverage.

Native checks pass: 15 units in both runtimes; Python 3.12 pilot/main replay,
both analyses, export readback, analytic/full verifier, 12 original FND envelopes
and both earlier inverse analyses. Main retains 672 scheduled slots and its
30 passed, six failed and 27 indeterminate claim dispositions. These old
failures are not removed by a passing numerical verifier.

No real heat/sensor/cooling record was acquired or fitted. Unknown gain/heat,
initial state, sensor loading/multiple lags, changes between test conditions,
clock error, time-varying h and full electrical/motion feedback alter the inverse
problem. Physical parameter identification, calibrated error coverage, aircraft
qualification and operating authority remain absent.

Storage Guard reports 12.1 GiB free against 34 GiB required at start. Existing
stdlib runtimes and bounded in-place evidence were used. Source export and
fresh installation remain unexecuted; no environment, source-tree copy, hardware
experiment or recovered-laptop merge was made.

The next useful evidence is independently characterized input/output gain,
cooling conditions and sensor loading, followed by a paired experimental design
with uncertainty-aware coefficient/parameter inference. The exact inverse
identifies what information can break the old ambiguity; it does not establish
that a physical campaign has supplied that information accurately.
