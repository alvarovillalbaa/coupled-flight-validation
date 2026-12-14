# Finite cooling rise leaves temperature separation sensitive to the error budget

All 648 positive-heat endpoint-twin pairs per ramp have distinct ideal readout
vectors at the five registered finite times. Under an authored 0.0001 K error
allowance per reading, only 195 pairs remain disjoint for the shortest ramp,
182 for the middle ramp and 156 for the longest. These are conditional
finite-vector box comparisons, not measured sensor capabilities or required
instrument resolution.

The [frozen successor](../../../../successors/finite-ramp-readout-v1/README.md)
retains every parent case and slot. It replaces the instantaneous cooling step
with three continuous, piecewise-linear ramps and compares temperatures rather
than derivative jumps. Each direction/heat scenario starts from its own exact
pre-ramp steady state; reverse is not a continuation of forward.

| Retained quantity | Count |
| --- | ---: |
| Exposed source cases | 576 |
| Parent direction/heat slots | 2304 |
| Finite-ramp scenarios | 6912 |
| Positive-heat endpoint-twin scenarios | 1944 |
| Equal-time continuum aliases | 648 |
| Zero-heat aliases | 2592 |
| Self-only repeated-cooling scenarios | 1728 |
| Numerical candidate trajectories | 3888 |
| Stored sample-difference enclosures | 9720 |
| Authored error-box views | 27648 |

The complete error-view counts are 5,753 DISJOINT, 14,983 OVERLAP and 6,912
NO_PAIR; none is numerically unresolved. The aliases remain analytic controls,
not extra independent observations. Repeated-cooling cases contain only one
candidate and make no pair-discrimination claim.

## Finite ramp and fixed observation design

For each candidate set, the exact reference time is the reciprocal of the
largest declared affine-generator row bound. It depends on all candidates and
the two known cooling endpoints, not the source identity or future readout.
Ramp duration is R times that reference, with R=1/4, 1 or 2. Read at reference
times [1/8, 1/4, 1/2, 1, 2]. This is an authored model-based clock and a fixed
sample vector, not an optimal experiment or calibrated sampling specification.
No continuous-time separation maximum is claimed.

For candidate vectors z0,z1 define Delta as the maximum absolute difference
over those five readings. Equal pointwise error boxes of radius epsilon are
disjoint exactly when Delta>2epsilon; they overlap when Delta<=2epsilon.
A midpoint vector proves existence of a common reading in the latter full
box. Overlap does not prove compatibility with a physically correlated error
process. All four budgets below are authored deterministic sensitivities.

| Ramp R | Error allowance K | Finite pairs | Disjoint | Overlap | Numerically unresolved |
| --- | --- | ---: | ---: | ---: | ---: |
| 1/4 | 0 | 648 | 648 | 0 | 0 |
| 1/4 | 1/100000000 | 648 | 625 | 23 | 0 |
| 1/4 | 1/1000000 | 648 | 485 | 163 | 0 |
| 1/4 | 1/10000 | 648 | 195 | 453 | 0 |
| 1 | 0 | 648 | 648 | 0 | 0 |
| 1 | 1/100000000 | 648 | 623 | 25 | 0 |
| 1 | 1/1000000 | 648 | 476 | 172 | 0 |
| 1 | 1/10000 | 648 | 182 | 466 | 0 |
| 2 | 0 | 648 | 648 | 0 | 0 |
| 2 | 1/100000000 | 648 | 618 | 30 | 0 |
| 2 | 1/1000000 | 648 | 449 | 199 | 0 |
| 2 | 1/10000 | 648 | 156 | 492 | 0 |

The following ranges enclose all finite-pair gaps for each ramp. They round
outward to 12 decimal places. They do not describe instrument uncertainty,
population effects or a distribution of real hardware.

| Ramp R | Enclosing sample-gap range K |
| --- | --- |
| 1/4 | [0.000000001017, 0.005279299928] |
| 1 | [0.000000000675, 0.003822265989] |
| 2 | [0.000000000386, 0.002299971862] |

Longer rise has fewer disjoint pairs in these registered groups and budgets.
No universal ordering over other clocks, observation horizons, profiles or
networks is established. The parent curvature-jump radii have units K/s² and
are not comparable sensor-error thresholds to these K-valued finite readings.

## What was calculated and independently checked

The prescribed-heat three-node network and all positive capacities/couplings
remain unchanged. Cooling is continuous through the ramp; no derivative
measurement is used. Normalized augmented-generator norm is at most one and
its affine slope norm at most four. Complex-time growth on the unit disc is
bounded by M exp(3)<21M. The standard Cauchy coefficient bound from
[NIST DLMF](https://dlmf.nist.gov/1.9#iii) gives a degree-32 whole-step tail
at step 1/8 bounded by 24M/8^33. Directed Decimal60 arithmetic adds that tail
at every step and propagates state intervals. Sample differences round outward
on a 2^-60 K lattice and pass a 1e-12 K numerical-width gate. This lattice and
gate are arithmetic choices, not ADC or physical error specifications.

The primary executes 311,040 exact coefficient identities checking cancellation
of internal heat exchange and the source/cooling terms. This verifies the
constructed affine generator, not an independently integrated heat ledger.

The separate audit eliminates the states to the time-varying scalar cubic,
including the h-prime terms that a substituted constant-cooling transfer would
omit. Decimal100, degree 40 and half steps 1/16 independently reconstruct
3,888 candidate trajectories and check all 9,720 stored differences. Output,
first derivative and second derivative match continuously at the ramp end.
The audit imports no new primary state, numeric or study code. The written
network, series recurrence rule and source lineage are shared; this is not
formal proof or independent arithmetic-library verification.

Zero heat has an identically zero trajectory under the declared initialization.
The parent's equal-time continuum retains the entire output equation for
arbitrary known cooling and matching initial conditions. That analytic proof
is reused, and its equal branch times, surface capacity and endpoint-capacity
sum are rechecked. Neither alias is inferred from finite numerical coincidence.
Internal core states can still differ. Self-only repeated-cooling cases remain
NO_PAIR rather than being promoted to parameter identification.

Twenty authored controls pass on Python 3.11.16 and 3.12.14. Four exact phase
replays reproduce first bytes. Twelve whole-report corruptions are refused;
five derived FND artifacts refuse 15 structured hash/producer/unit changes.
Those identity checks do not establish scientific applicability. All 12 native
checks pass, retaining 15 native tests per runtime, 84 pilot and 672 main slots,
analytic checks, 12 native envelopes and three native tamper refusals. The
original main claim dispositions remain 30 passed, six failed and 27
indeterminate; these are still synthetic-model claims, not physical acceptance.

Three complete CSVs retain [all 6,912 scenarios](ramp-readout-slots.csv),
[all 9,720 sample differences](ramp-readout-samples.csv) and
[all 12 finite-pair budget groups](ramp-readout-noise.csv): 16,644 rows.
The [analysis](ramp-readout-analysis.json) and
[verification receipt](ramp-readout-verification.json) bind every table,
outward display, runtime observation and preservation check.

## Applicability and remaining evidence

[NIST SP250-91 section 1.4.1](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.250-91.pdf)
discusses installed thermometer response as a composite of thermal processes.
That passage was inspected as context only. No cryogenic time or calibration
coefficient enters this authored model. Actual cooling response, initial-state
and settling uncertainty, sensor gain/electronic lag, timing, noise and model
discrepancy remain uncharacterized. No equipment resolution requirement,
physical parameter estimate, native model admission, full electrothermal/motion
equivalence, flight control or operating authority follows.

The next evidence is a supported cooling/readout/initial-state model and
independently observed trajectories before prospective design or physical
identification. All parent findings and failures remain unchanged. No new
source body, copy, installation, dependency, hardware or publication occurred.
Source export and fresh installation remain storage-gated. Recovered-laptop
data remain unmerged pending provenance reconciliation; the full goal is active.

Presentation erratum: the frozen derivation's phrase `lag,+gain` means
`lag, gain`. Frozen bytes are preserved; no equation, assumption or outcome
changes with this punctuation correction.
