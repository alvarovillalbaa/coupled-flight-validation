# What an AE-06 surface thermometer cannot identify alone

Recorded: 2026-11-18. Version: `ae06/surface-identifiability/1.0.0`.

For the isolated fixed-split two-node model, exact surface temperature under
known prescribed heat and constant convection need not uniquely identify total
thermal capacity and internal conductance. The [derivation](../../../../successors/surface-identifiability-v1/reference.md)
constructs an exact second positive parameter member with the same zero-state
transfer function. This is a two-branch structural ambiguity under explicit
assumptions, not an empirical finding or a general impossibility theorem.

The [registered study](../../../../successors/surface-identifiability-v1/protocol.json)
retains 19 parameter cards: 17 distinct pairs and two inverse-fold controls where
the members coincide. Each has step, pulse and ramp heat probes, two known
convection holds, both parameter members and three RK4 steps: 684 solves.
They are authored numerical conditions, not 684 independent experiments.

For the original nominal card's thermal parameters, the paired alternatives are:

| Quantity | Original parameter member | Paired alternative |
| --- | ---: | ---: |
| Total capacity, J/K | 1,800 | 450 |
| Internal conductance, W/K | 12 | 0.75 |
| First convection, W/K | 5 | 5 |
| Surface transfer coefficient A, W s²/K | 64,800 | 64,800 |
| Surface transfer coefficient B, J/K | 2,250 | 2,250 |
| Surface rise at 120 s under 100 W, K | 3.816125 | 3.816125 |
| Core rise at the same sample, K | 7.664150 | 38.288851 |

The exact coefficient identity establishes equal zero-state surface response to
arbitrary prescribed heat in this subsystem, rather than merely a successful fit
to three profiles. Total stored heat also agrees because input and rejected heat
agree. Core temperature remains different. All values are hypothetical rises;
the probes do not evaluate the full simulator's temperature stop or derating rules.

Two additional information routes are conditional:

- A known nonzero heat step gives core initial slope `q/(0.6*C)`. The nominal
  pair predicts approximately 0.092593 versus 0.370370 K/s at 100 W. Actual
  temperature sampling, derivative noise and bandwidth are not modeled. The
  ramp starts at zero heat and supplies no initial-slope discrimination there.
- Two independently known convection coefficients identify the intercept and
  slope of `B(h)`, hence C and k. The same paired system must be retained across
  experiments. At h=5.6 W/K, the nominal members give B=2,304 versus 2,466 J/K;
  their sampled surface rises at 120 s differ by about 0.17268 K in the step
  probe. A declared velocity-to-h formula is not independent physical h calibration.

Exact identification can remain practically sensitive. Near the inverse fold,
the chosen-branch relative condition reaches 1,999 or 2,001 in the registered
near-fold cards. Across 68 distinct-pair/error-budget combinations, core-slope
intervals separate 60 and overlap in eight; second-h B intervals separate 56
and overlap in 12. Eight duplicate-parameter controls remain separately labeled.
Eighteen of 76 authored A/B rectangles include nonreal-root coefficient corners;
two zero-error fold controls have one coincident root. These boxes are sensitivity
assumptions, not instrument coverage or confidence regions.

Even with h exact, independent 1% errors in the nominal B values at h=5 and 5.6
give a capacity interval of 1,398–2,202 J/K: approximately +/-22.3% around 1,800.
Physical heat and convection uncertainty would add to this inverse problem.
No actual parameter was fitted, measured or assigned a posterior interval.

The [primary capture](../../../../successors/surface-identifiability-v1/results/study.json)
closes heat balances to 2.22e-15 relatively; same-h surface-pair sample differences
stay below 1.25e-14 K. The [independent audit](../../../../successors/surface-identifiability-v1/results/audit.json)
passes 27,588 Decimal80 comparisons against a separate analytic scalar-ODE
solution. The fine-step sample error stays below 3.51e-11 K. Another 304 direct
native-RHS comparisons differ by at most 2.23e-16 K/s. No continuous peak bound,
formal proof, independent physical model or empirical validation is claimed.

The audit's 2,227 counter includes algebraic, metadata/cardinality and numerical
invariant groups. Its frozen field name overstates an exclusively rational
interpretation; the [counter clarification](surface-identifiability-counter-scope.json)
retains the original artifact and gives the corrected scope without altering
any computation, gate or result. The [descriptive readback](surface-identifiability-analysis.json)
and [per-card table](surface-identifiability-cards.csv) reproduce the numbers.
Nineteen authored controls pass per Python 3.11/3.12 runtime, and both frozen
phases replay byte-for-byte on both. [Four FND envelopes](surface-identifiability-fnd.json)
verify payload integrity, with 12 in-memory forgeries rejected.

The full original simulator has temperature-dependent electrical heat and
motion-dependent convection. Those feedbacks and unknown initial states change
the inverse problem; no full coupled equivalence follows. Original pilot/main
results, including failed and indeterminate credibility dispositions, and bounded
observation v2 are preserved. The contextual [source review](surface-identifiability-source-review.json)
adds no experimental values or calibration evidence.

The next measurement-design step should specify independently traceable heat,
core/surface placement and bandwidth, convection identification and held-out
physical units before fitting parameters. This remains a future laboratory
campaign, as in the original measurement plan. The [verification](surface-identifiability-verification.json)
records source preservation and checks. Storage Guard reports 16.9 GiB free
against 34.0 GiB required; gitless source export and fresh installation remain
unexecuted. No physical operation, publication, operating authority or
recovered-laptop merge occurred; the wider research objective stays active.
