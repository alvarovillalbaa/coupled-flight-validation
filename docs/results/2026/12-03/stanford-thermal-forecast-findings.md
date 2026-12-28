# Does a second thermal mode improve predictions on a held-out cell?

With four surface readings through 90 seconds, the second
mode lowers mean absolute error over the first three forecast
times. At the primary 240-second target, mean error rises from
**0.243 to 0.254 K**. It improves **53 of 108** traces and
**8 of 18** groups at that horizon. The registered criterion of
lower error both pooled and in every group fails.
[Per-trace forecasts and exact scores](../../../../successors/stanford-thermal-forecast-v1/results/study.json)

| Forecast time after first reading | Persistence MAE (K) | No-loss line MAE (K) | One mode MAE (K) | Two modes MAE (K) |
|---|---:|---:|---:|---:|
| 120 s | 0.809 | 0.105 | 0.153 | 0.072 |
| 150 s | 1.552 | 0.158 | 0.162 | 0.097 |
| 180 s | 2.229 | 0.289 | 0.160 | 0.135 |
| 210 s | 2.845 | 0.493 | 0.183 | 0.190 |
| 240 s | 3.408 | 0.756 | 0.243 | 0.254 |

Within the 18 traces whose nine-point surface grids exclude
the single-state fit at ±0.25 K, the 240-second mean forecast
error rises from **0.382 to 0.523 K**. Two modes improve seven
of these traces and worsen eleven. Across the full cohort
the highest 240-second error decreases from 1.381 to 1.235 K.
[Earlier all-observation fit](stanford-thermal-modes-findings.md)

For each target, only the other five cells at the same model,
chamber setting and nominal rate select the retention values.
The target's readings through 90 seconds set its opening
level and amplitudes. Both modal families use the same
prediction times and evaluation data. The earlier fit-failure
label enters only the subgroup analysis.
[Frozen method](../../../../successors/stanford-thermal-forecast-v1/README.md)

The independent audit rebuilt 29,916 candidate forecasts in
a different basis. It verified all 108 held-out predictions
and 216 tests that changed the target's late temperatures.
Those changes left the selected rates and forecasts unchanged.
The study replayed byte for byte from the pinned EN-02 source
in a Gitless stage with networking disabled. Native AE-06
unit, analytic, replay, analysis, FND-01 and source export
checks passed.
[Verification](stanford-thermal-forecast-verification.json)

The comparison tests the recorded surface response of
eighteen specimens from one campaign. Performance with new
production lots, new discharge conditions and calibrated
measurement latency remains open.
