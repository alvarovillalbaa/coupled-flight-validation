# AE-06: cooling changes can label thermal branches, but not every hidden capacity

A known within-test cooling change distinguishes the endpoint-reversed models
with unequal branch times in this prescribed-heat network. The equal-time open
continuum remains indistinguishable at the readout even with time-varying known
cooling and matched initialization. These are different structural outcomes;
neither is physical sensor identification or an experimental detection result.

The [protocol](../../../../successors/cooling-switch-v1/protocol.json),
[derivation](../../../../successors/cooling-switch-v1/reference.md),
[study](../../../../successors/cooling-switch-v1/results/study.json) and
[independent scalar audit](../../../../successors/cooling-switch-v1/results/audit.json)
retain all 576 exposed parent cases, representing 144 authored system IDs.
Each is crossed with two separately initialized cooling directions and q=0,1 W.
All 2,304 slots remain:

| Slot disposition | Slots |
| --- | ---: |
| TWO_CANDIDATES_DISTINGUISHED | 648 |
| CONTINUUM_PERSISTS | 216 |
| ZERO_HEAT_NO_DISCRIMINATION | 864 |
| NO_COOLING_CHANGE | 576 |

There are no unresolved or dropped slots. No-change status takes precedence:
those 576 slots include 288 zero-heat and 288 positive-heat controls. The
remaining 864 zero-heat slots have a genuine cooling change but no response
from their zero-rise steady initial state. Reverse is a separate steady-start
scenario, not the return leg of an executed trajectory. Counts are model views,
not independent measurements, networks or test campaigns.

The network keeps positive core/surface/sensor capacities and two internal
conductances, with known prescribed heat, unit sensor gain and a constant
ambient reference. All parameters and ideal cooling steps are authored. For
branch times x=Cc/k,y=Cm/g, set u=x+y,v=xy and A=Cs*u+x*Cm+y*Cc. Eliminating
the internal states gives the exact readout equation for z=Tm:

```
Cs*v*z''' + (A+h*v)*z''
 + (Cc+Cs+Cm+h*u+h'*v)*z' + (h+x*h')*z = q.
```

The derivative-of-cooling terms matter: differentiation does not commute with
multiplication by h(t). Merely inserting h(t) into the old constant-h transfer
would miss them. Endpoint reversal preserves every constant-h coefficient,
but exchanges x*h'*z and y*h'*z. This supplies a new intervention without
contradicting the parent's all-constant-cooling ambiguity theorem.

Across an ideal finite cooling step, temperatures and z,z' are continuous,
while `[z'']=-Delta_h*(z+y*z')/(Cs*y)`. Each slot starts at its own exact
pre-switch steady state, so z=q/h_before and z'=0. With positive q, a nonzero
cooling change and unequal x,y, the two candidate curvature jumps differ.
The jump-only selector chooses the source-consistent candidate in all 648 such
slots, under exact model arithmetic. Surface capacity comes from the preceding
constant-transfer inverse in admitted cases. The feature whitelist excludes
source parameters/labels, private core state, known-sensor facts and future
higher derivatives. Source agreement is checked only after selection.

When x=y, the entire time-varying scalar equation depends only on Cs,x and
Cc+Cm. Every positive split of that endpoint-capacity sum retains the same
equation and switch matching conditions. Matched zero-output initial jets, or
the stated consistent steady initial conditions, therefore preserve output
equivalence under known prescribed heat/cooling histories. The study retains
108 parent-case continuum certificates across 36 source system IDs and all
three existing rational witnesses per case. The three witnesses are not the
extent of the open continuum. Different internal core temperatures and full
electrothermal/motion feedback remain outside this output-equivalence result.

The tables below show all positive-heat slots, grouped by parent generator
labels for interpretation only. Those labels are not selector inputs. Every
row has 288 slots; together each table accounts for all 1,152 positive-heat
slots. Half-gap is half the absolute difference between candidate curvature
jumps, in K/s². Each displayed interval rounds outward to 12 decimals around
the minimum/maximum across the applicable slots; it is not a confidence interval.

| Source sensor/core branch-time ratio | Positive-heat slots | Twins distinguished | Continuum persists | No cooling change | Half-gap envelope K/s² |
| --- | ---: | ---: | ---: | ---: | --- |
| 1/2 | 288 | 216 | 0 | 72 | [0.000000036670, 0.000019753087] |
| 1 | 288 | 0 | 216 | 72 | not applicable |
| 101/100 | 288 | 216 | 0 | 72 | [0.000000000363, 0.000000195576] |
| 2 | 288 | 216 | 0 | 72 | [0.000000018335, 0.000009876544] |

| Source second/first cooling ratio | Positive-heat slots | Twins distinguished | Continuum persists | No cooling change | Half-gap envelope K/s² |
| --- | ---: | ---: | ---: | ---: | --- |
| 1/2 | 288 | 216 | 72 | 0 | [0.000000018335, 0.000019753087] |
| 2 | 288 | 216 | 72 | 0 | [0.000000018335, 0.000019753087] |
| 101/100 | 288 | 216 | 72 | 0 | [0.000000000363, 0.000000197531] |
| 1 | 288 | 0 | 0 | 288 | not applicable |

For two exact predicted curvatures, equal absolute-error intervals are disjoint
only for an error radius strictly below their half-gap. That is a mathematical
separation statement. No actual curvature noise, differentiation accuracy,
cooling bandwidth, parameter uncertainty or settling error has been measured
or propagated. These small values are not a sufficient instrument specification
or evidence that the discrimination is experimentally attainable.

The primary retains 4,464 candidate views and 31,248 output derivative values
of orders zero through six. They are exact derivatives at the switch, not a
finite-time Taylor approximation, integrated trajectory or convergence study.
It verifies 4,608 source and 26,784 candidate differentiated energy identities.
The independent audit imports neither primary state model nor selector/study.
It rebuilds 3,384 state determinants and all 31,248 candidate derivative values
through the scalar cubic recurrence, then checks 22,464 energy identities using
separate surface/core reconstruction. The two calculations share parent data,
IO and written physics; they provide neither a formal proof-assistant certificate
nor independent scientific or physical validation.

Three complete CSV tables retain [source cases](cooling-switch-cases.csv),
[switch slots](cooling-switch-slots.csv) and [candidate output derivatives](cooling-switch-jets.csv):
7,344 rows and 82,080 cells, including zero/no-change controls. The
[analysis record](cooling-switch-analysis.json) binds every table and displayed
bound. Twenty authored controls pass in each runtime; four exact study/audit
phase replays pass on Python 3.11.16/3.12.14. Twelve complete-report forgeries
are refused. Five unit-bound FND artifacts pass with 15 structured tamper
refusals, and five runtime readbacks pass. No observation dataset is invented.

Native checks retain 15 unit tests per runtime, exact pilot/main replay,
analysis, export readback, analytical controls and existing inverse-study
readbacks. Pilot/main retain 84/672 slots. The original main dossier still has
30 passed, six failed and 27 indeterminate claims; those outcomes are unchanged.
The current FND checker passes 12 envelopes, a linked bundle and three tamper
refusals. Native synthetic verification supplies no additional sensor evidence.

The [source review](../../../../successors/cooling-switch-v1/source-review.json)
records methodological inspection of [NIST SP250-91, section 1.4.1](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.250-91.pdf).
No source table, figure, calibration parameter, response-time number or original
publisher-body digest is imported. The new elimination and intervention proof
are derived for the pinned authored network, not attributed to NIST.

The [owner receipt](cooling-switch-verification.json) and
[workspace receipt](../../../../../docs/results/2026/11-19/cooling-switch-verification.json)
bind new evidence and preservation checks. Every earlier inverse, alias,
failed/indeterminate claim and physical-validation restriction remains intact.
Source export/fresh installation remain storage-gated; no environments,
dependencies, branches, commits, PRs, infrastructure or hardware were created.
Recovered-laptop work remains unmerged and the portfolio goal is active.
Next useful evidence is independently known dynamic cooling, initial thermal
state/settling, readout gain/bandwidth and metrology, followed by a finite-rise,
noise-aware prospective design. Physical parameter fitting and full coupled
simulation admission remain open.
