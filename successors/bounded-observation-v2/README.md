# Bounded observation comparison v2

This isolated successor corrects two defects in AE-06's frozen observation
comparison. A flat synchronization trajectory admits multiple offsets, but the
old routine selects the first tied candidate and treats half the grid spacing
as timing uncertainty. In the retained authored counterexample it reports RMSE
2 m, interval [1.5, 2.5] m and failure, although a fully compatible 2 s offset
gives zero evaluation error. The old routine also promotes an unverified
`independent_measurement` label directly to `physical_validation: true`.

The new API `bounded_observation.compare(request)` retains the complete union
of compatible offset intervals and always withholds empirical acceptance.
The [example request](examples/request.json) is a full T2 input template.
From the repository root, with existing Python and no installation:

```sh
python3.12 successors/bounded-observation-v2/assess.py --input successors/bounded-observation-v2/examples/request.json
PYTHONPATH=successors/bounded-observation-v2 python3.12 -B -m unittest discover -s successors/bounded-observation-v2/tests
python3.12 successors/bounded-observation-v2/assess.py --check
python3.12 successors/bounded-observation-v2/verify_source_export.py --check
```

`--input REQUEST --output NEW.json` exclusively creates a comparison record;
it refuses an existing output. The diagnostic's first result is similarly
exclusive. All runtime inputs are local, and the mathematical comparator is
standard-library only. The unchanged original API and studies remain legacy
evidence; this successor does not silently alter their results.

## Clock and physical identity contract

Synchronization and evaluation have distinct registered campaign IDs. Each has
its own reference prediction and observation series. A prediction/observation
pair must name the same `compared_system_id` and `frame_origin_id`, quantity,
units and ENU-up frame. Generic `provenance.source_description` may differ
between model and instrument and is never substituted for physical identity.
The synchronization target may differ from the evaluation target; transporting
their clock relationship requires the explicit constant-offset assumption.
Evaluation cannot overlap model-calibration or synchronization campaigns.

Point time grids, minimum coverage and RMSE tolerance are explicit in the
protocol. Source/version, declared research rights, calibration reference and
simultaneous absolute value/timestamp-bound semantics are required. Missing,
rejected, imputed, absent and unsupported evaluation points remain in the full
registered denominator. No sample is interpolated into a missing observation.
Caller declarations of rights, independence, registration, calibration and
system identity remain unverified.

The reference is the explicitly supplied **piecewise-linear reconstruction**,
not an inferred continuous aircraft trajectory. Synchronization bounds must
include error in that reference as well as measurement error. A reference bias
can otherwise masquerade as clock offset; this algorithm cannot resolve that
physical confounding. Constant-offset transport excludes unmodeled clock drift
and campaign resets. `declared_measurement` is an unverified input class and
does not enable physical validation, maintenance or flight authority.

## Offset-set derivation

Let reference time be `t_ref = t_observed - delta + epsilon`, where delta is the
shared constant offset and `abs(epsilon) <= timestamp_bound`. For one observed
value y and simultaneous absolute bound u, invert the reference's band
`[y-u, y+u]` over every linear segment. Every compatible reference-time interval
`[a,b]` maps to the offset interval
`[t_observed-b-timestamp_bound, t_observed-a+timestamp_bound]`.
Intersect these unions across all usable synchronization samples and the
registered offset domain. Flats and disconnected inverse sets stay explicit.
No least-squares point choice is promoted to an identified interval.

The entire registered synchronization offset/timestamp domain must be supported
by its reference; unsupported calibration support rejects the request rather
than silently shrinking the prior. Incompatible synchronization bounds return
an empty set and an indeterminate comparison, rather than a false model failure.
Insufficient synchronization coverage likewise withholds disposition.

For each usable evaluation point, find the minimum/maximum reference value over
every compatible offset interval and its timestamp bound, including all enclosed
reference knots. Subtract the observed value interval. The metric is an
**unweighted RMS over paired registered point observations**, not
the simulator's time-integrated tracking RMSE. RMS of each residual interval's
minimum absolute value bounds the point RMSE below; RMS of its maximum absolute
value bounds it above. This encloses the shared-offset problem conservatively.
It ignores cross-row correlation and may include unattainable residual choices;
it is not an exact attainable RMSE range or probabilistic interval.

The strict pass/fail inequalities apply only to that paired point metric after
the declared coverage gates. If minimum evaluation coverage is below one,
`metric_scope` remains `paired_registered_evaluation_points_only` and the full
scheduled-grid RMSE is explicitly `not_assessed`. A pass never fills the
unpaired points or transfers the result to another sampling design.

Inverse calculations retain declared numeric padding of 1e-8 m and 1e-9 s.
Clock-window arithmetic and reference evaluation use exact rational forms of
the supplied binary64 numbers, with outward-rounded bounds; final RMS is rounded
outward. This avoids false precision from subtracting a small clock offset at
a large time origin. These are numerical precautions, not measured uncertainty
or a machine-checked interval implementation. Supported inputs have at most
256 points/knots, times/values within ±1e6, time spacing at least 1e-6 s and
offset/timestamp magnitudes at most 3600 s. These are software numeric limits.

## Evidence and remaining limits

[The exploratory protocol](protocol.json) and [seven-case diagnostic](results/diagnostic.json)
retain flat, identifiable, disconnected, incomplete and incompatible timing
cases, plus a deliberately unverified measurement label. All values remain
authored fixtures. Eighteen tests independently exercise analytic offsets,
absolute-bound algebra, disconnected sets, coverage, identity, source binding,
chronology, numeric rejection, exact support endpoints and large-origin timing.
Evaluation values cannot influence synchronization fitting.

There are no new measurements, fresh holdout, clock-drift model or verified
instrument/aircraft uncertainty. No physical acceptance follows from these
software checks. The original solver, pilot/main freezes, ledgers and reported
scientific limits remain unchanged.

The successor's source-export check copies only five owned runtime/example/test
files, removes Git and sibling-package assumptions, and verifies socket/DNS
denial before exercising all 18 tests and exact CLI equality. It removes its
temporary directory. This proves that bounded export only; it does not reissue
the original simulator's source export or establish a fresh installation.

The [canonical verification receipt](../../docs/results/2026/11-16/bounded-observation-v2-verification.json)
records current-source checks, existing-environment FND-01 results, dependency
preflight limits and exact source hashes.
