# Coupled electric-aircraft proxy: verification and credibility study

Last updated: 2026-11-05

## Question and bounded contribution

Can a staged co-simulation workbench expose interaction errors that isolated
component checks miss? This release supplies an executable answer for a finite,
authored vertical-aircraft proxy. It does not estimate real aircraft accuracy.
The explicit physical conclusion is **verified/cross-compared but not physically
validated**. The independent product is the reusable contract/runner/comparison /
credibility pipeline, including its negative and indeterminate outcomes.

The [source AE-06 spec](../docs/provenance/AE-06-coupled-flight-validation.md) and
[method](../docs/provenance/01-research-method.md) define the research contract.
The [model reference](../docs/references/model.md) defines equations, causal
information, numerical methods and all assumptions. NASA-STD-7009B informs
intended-use credibility records; no compliance or certification is claimed.

## Protocol and evidence lineage

The pilot used world 0: 28 scenarios and 84 arm executions. Its numerical and
resource screening preceded main freeze. The main enumerated worlds 1..8:
224 scenarios × 3 arms = 672 scheduled and attempted executions. Each world
contains 7 families × a matched 2×2 heat/resistance design. Three nominal
families are level, climb and climb/descent; four fault families cover hot
resistive supply/derating, cold degraded supply, gust/localization/dropout and
communication delay/derating. This coverage is not a complete hazard catalogue.

The unit is a synthetic world block; timestamps, arms, families and factor cells
within a world are paired. Sample size is a bounded finite-grid enumeration
after pilot cost screening, not a population power or reliability study. No
physical units, measured campaigns, model providers or human raters were used.
Authored input rights/splits are recorded in FND-01 dataset metadata. There are
no training or calibration parameters hidden in the main outcomes.

Protocols, jitter tapes, model cards, source/test scripts and environment are
digest-bound by [pilot](../experiments/pilot-freeze.json) and
[main](../experiments/main-freeze.json) freezes. Local Git revisions identify
the source at freeze; per-file hashes support reproduction without Git. Full
ledgers are [pilot](../results/pilot/study.json.gz) and
[main](../results/main/study.json.gz). Host start/end/duration/platform are kept
separately in execution records; they do not drive simulated events. No result
was excluded, retried or replaced. No protocol deviation changed the study.

## Results

All 672 main executions produced numerical outputs; no scheduled case was
unattempted and no solver exception occurred. Numerical validity is separate
from mission completion, which requires duration, tracking and limit criteria.

| Variant | Mission completion | Cross-code credibility dispositions |
|---|---:|---|
| Loose components | 190 / 224 | 5 passed, 4 failed, 12 indeterminate |
| Coupled one-node | 133 / 224 | 21 passed |
| Two-node thermal model | 128 / 224 | 4 passed, 2 failed, 15 indeterminate |

The loose arm can report completion while ignoring available propulsion power
in its motion response. Its higher completion count therefore cannot establish
superiority. The coupled arm's cross-code agreement is expected for the common
one-node formulation; it is not independent physical validation.

Primary energy change under 0.5→0.25 s refinement was at most 0.01909%, passing
the provisional 1% screen. Common one-node Heun/RK4 energy discrepancy was at
most 0.00003104%, passing the frozen 0.1% cross-code threshold. Electrical,
constant-command relaxation and RC analytic relative errors were below
1.89e-15, passing 0.1%. Independent Decimal arithmetic checked 720 representative
intervals per stage across all three arms, maximum normalized ledger residual
8.69e-14. These checks verify the implemented toy equations and bookkeeping.

The primary hot/high-resistance coupled energy interaction
`E11-E10-E01+E00` averaged **−4,413.92 J**, with the complete eight-world range
**[−11,694.06, +314.88] J**. The range crosses zero and the 100 J practical-effect
screen; do not claim a consistent directional effect in that family. Other
family interactions are preserved separately; their means range from about
−1.52 kJ to −14.72 kJ. These are finite-grid descriptions, not confidence
intervals or independent population tests.

The two-node model was closer to the common one-node numerical reference in
**0 / 224** paired scenarios. That result establishes disagreement after adding
an uncalibrated thermal degree of freedom. Because the reference itself has the
one-node structure, it cannot rank the models' real predictive accuracy. H2
about physical prediction remains untested. Conductance half/double sensitivity
and timestep uncertainty remain distinct in each claim's budget.

Across the 63 main arm/family/metric claims, 30 passed, 6 failed and 27 were
indeterminate. Their [complete discrepancy distributions and uncertainty
budgets](main/dossier.json) preserve energy J, tracking m and temperature K
separately. These finite-grid envelopes carry no calibrated population coverage.
Missing physical model discrepancy and sensor uncertainty are not replaced by
zero. Physical validation remains indeterminate for every variant.

![Coupled energy interactions across synthetic worlds](main/interactions.svg)

## Reproduction and reusable artifacts

The [verification receipt](../docs/results/2026/11-05/verification.json) records
15 T2 tests, analytic and Decimal checks, exact source-snapshot checks, SVG
parsing, 12 FND-01 envelopes, a linked bundle, three typed domain imports and
three tamper rejections. A [gitless source export](../docs/results/2026/11-05/source-export.json)
recomputed both studies, analyses and interchange outputs with networking
denied. The same main outputs replayed exactly under Python 3.11 and 3.12.
This reuses existing interpreters; it is not a fresh dependency installation or
hosted CI. A receipt-helper import initially lacked `scripts` in PYTHONPATH;
correcting the invocation required no source, protocol or result change.

Native versioned model/scenario/graph files can be imported through confined
digest-checked adapters. Optional AE-01/02/03/04/05/08 and EN-02 producers need
explicit conversion into these contracts; no live package coupling or claim of
full sibling integration is made. Dossiers and domain limits are available as
FND-01 payloads for feedback to producers. Native observation replay demonstrates
separate synchronization/evaluation campaigns on an authored linear fixture.

## Limitations and next evidence

This toy omits lateral dynamics, real aerodynamics, chemistry, catastrophic
faults and empirical thermal calibration. Initial estimator prior is zero
altitude until the first available sensor sample; startup transients are part
of the frozen scenarios. The reference shares orchestration and assumptions;
cross-code common-mode errors remain possible. Actual signal/model metadata
supplied by future users needs independent provenance review. Quantized jitter
is a synthetic robustness intervention, not measured scheduler behavior.

H1 is conditional on this finite authored system. H2 cannot be assessed against
physical truth here. H3 has executable rejection/indeterminate domain gates,
but no evidence of human reviewer effectiveness. The human research review is
deferred by the user's instruction; no review is represented as completed.

The prioritized [measurement plan](../validation/measurement-plan.md) specifies
calibrated electrical/thermal data, independent physical units/campaigns,
identifiability/covariance, clock alignment and intended decision margins. No
bench, HIL, flight, aircraft acceptance, operational controller, certification
or product qualification claim follows from this release. A clear gap analysis
is the current physical-validation outcome.
