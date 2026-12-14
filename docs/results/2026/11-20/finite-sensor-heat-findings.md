# Finite sensor-heat readings under authored error boxes

Version `ae06/finite-sensor-heat/1.0.0`,2026-11-20. The
[protocol](../../../../successors/finite-sensor-heat-v1/protocol.json),
[derivation](../../../../successors/finite-sensor-heat-v1/reference.md),
[study](../../../../successors/finite-sensor-heat-v1/results/study.json),
[audit](../../../../successors/finite-sensor-heat-v1/results/audit.json) and
[verification](finite-sensor-heat-verification.json) retain the entire matrix.

Under an authored ±0.0001K independent point-error box,a modeled1mW sensor-
heat step separates108/1224 nontrivial old pairs at1s and840/1224 at100s.
At10mW,the count reaches1128/1224 at10000s. Complete ideal transfer uniqueness
therefore does not automatically supply discrimination at these finite readings
and tolerances. These are conditional model sensitivities,not measured sensor
performance,noise calibration or physical parameter identification.

## Full cohort and finite experiment assumptions

All576 old source cases,1152 setting roles and1944 witness roles remain.
The old core-input transfer is identical within each pair. Of the pairs,1224
have structurally different sensor-heat transfers;720 are exact source-network
replays and remain explicit controls. These are mathematical roles with duplicate
networks/settings,not independent specimens or observations. Exact parameter
deduplication yields1328 response cards,including576 unique source/network-
setting cards. No new measurement,source acquisition or experiment is supplied.

Both core input0 and a calibrated sensor heat step start from zero ambient-
subtracted temperatures. Actual heat,node placement,readout/clock gain and
constant unchanged coefficients/cooling are assumptions. A real added heater
or self-heating probe would require independent support for those assumptions.
The old unknown-heat-gain scale family is preserved;an unmetered experiment
does not gain an absolute thermal scale merely by adopting this calculation.
The input step is ideal and instantaneous;heater startup and finite actuator
bandwidth are not modeled or qualified.

Readings are at0,1,100,10000s. The initial-only protocol,each positive single
time and all three positive readings are separate profiles. A sixth profile
uses the exact steady-state limit,explicitly not a finite reading. Heat steps
are0.001/0.01W and point-error half-widths0/0.0001/0.001K,all authored
sensitivities fixed before the complete matrix. No timing/amplitude optimization,
continuous maximum or finite-sample inverse over all positive networks follows.

## Noise-box decisions,with denominators retained

For each pair/profile let delta be the maximum absolute sensor difference in
the selected vector. Independent ±B boxes are disjoint iff delta>2B. Certify
disjointness from a lower delta bound>2B,and overlap from an upper<=2B;
otherwise retain arithmetic uncertainty. Overlap permits a common vector in
independent component boxes,without claiming a physically correlated error
realization. Computational interval width is not a sensor error budget.

At B=0.0001K,the counts of DISJOINT_BOXES among the1224 nontrivial roles are:

| Readout profile | 1mW | 10mW |
| --- | ---: | ---: |
| Initial only | 0 | 0 |
| 1s | 108 | 432 |
| 100s | 840 | 996 |
| 10000s | 840 | 1128 |
| Three positive-time readings | 840 | 1128 |
| Exact steady-state limit,not a sample | 840 | 1128 |

Thus384 roles at1mW and96 at10mW still overlap in the three-reading vector
at this tolerance. In this frozen grid,the combined vector adds no disjoint
roles beyond10000s;the late finite and DC classifications also coincide for
all registered heat/budget strata. Those are classification equalities,not
exact equality of the finite and limiting temperatures or an optimal timing
claim. All72 transition cards retain role-level changes,including the732
overlap-to-disjoint changes from1s to100s at1mW/B=0.0001K.

At zero point-error budget,all1224 nontrivial roles separate at every positive
single time and at the limit;initial values coincide. Every720 identity control
overlaps at every heat,profile and budget. Across all69984 decision roles,
25788 are disjoint,44196 overlap and none has unresolved arithmetic. These
role counts are not independent trials or population detection probabilities.
All72 complete strata and all budgets are in the [group table](finite-sensor-heat-groups.csv);
the [transition table](finite-sensor-heat-transitions.csv) keeps all registered
profile comparisons rather than comparing totals alone.

The old nontrivial cohort happens to have different DCresponses in all1224
roles. This is not universal:the authored equal-k/g,unequal-endpoint-capacity
unit control retains identical DC but different finite sensor transients. It
checks the limitation without being inserted into the source cohort.

## Independent certified finite responses

For the constant positive network,A is Metzler with nonpositive row sums;
exp(At) is nonnegative substochastic. Its exact unit-step steady state is
s=(1/h,1/h,1/h+1/g),and x(t)=s−exp(At)s. Positive heat gives0<=x(t)<=s.
The primary uses nonnegative uniformization,Taylor20 rational scalar bounds,
96bit outward matrix squaring and a fixed1e−12K/W computational padding.

The auditor independently uses a signed matrix Taylor24 norm bound and112bit
center/radius squaring. All15936 independently bounded scalar temperatures
lie inside their stored primary boxes. All1328 response cards meet the
3e−12K/W numerical-width target. This target is computational,without physical
uncertainty or hardware-resolution meaning. Fresh state/cofactor determinants
check21672 transfer coefficients;9720 pair-distance intervals and69984 decisions
are rebuilt without importing the new primary model or numeric solver.

The [response table](finite-sensor-heat-responses.csv.gz),
[all source views](finite-sensor-heat-source-views.csv),
[all pairs](finite-sensor-heat-pairs.csv),[distance boxes](finite-sensor-heat-distances.csv.gz)
and [complete decision table](finite-sensor-heat-decisions.csv.gz) retain every
card,including analytic initial/identity zero controls. The proof tape contains
4564362 canonical/832686 compressed bytes. Seven CSV tables retain88256 rows
and804704 cells,with logical/container hashes checked separately.

## Verification and next evidence

Twenty authored controls pass per runtime,including a closed-form endpoint-
difference identity,steady-state,scaling,independent containment and threshold
boundary checks. Source-only intake precedes the complete frozen matrix. Four
exact study/audit phase replays pass Python3.11/3.12. Eight full-report and four
logical numeric/decision-proof corruptions are refused. Seven derived FND-01
artifacts pass21 generic plus three transitive tape-binding refusals. Readback
checks the already-passed corruption receipt without reexecuting those controls.

Separate arithmetic shares the written network,Fraction,serialization and old
source cases. It is not a separate arithmetic library,a formal proof assistant
or independent human/physical review. Pure parameter/time response caching does
not skip any role,distance,containment or decision validation.

Nine native checks preserve15 units per runtime,84 pilot/672 main slots,
analytic error below1.89e−15 and12 FND envelopes. The main30 passed/6 failed/
27 indeterminate claims remain unchanged. The
[workspace receipt](../../../../../docs/results/2026/11-20/finite-sensor-heat-verification.json)
preserves329 old owner files and13 frozen files by hash,bytes and nanosecond
timestamp,alongside23 nonowner statuses and96 Git identity fields. Root18
unit tests and all24 `git diff --check` pass.

Next:independently support heat delivery/input location,clock/readout/ambient
calibration,initial state and fixed installed topology before designing a
physical observation comparison. Correlated errors,extra modes,time-varying
properties,physical validation and a noise-aware global estimator remain open.
No native admission,hardware,publication,operating authority or recovered-laptop
merge;source export/fresh installation remain storage-gated.
