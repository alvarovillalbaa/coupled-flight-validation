# A fixed average improves the later Stanford thermal forecasts

At 240 seconds, the fixed equal-weight average of the one-
and two-mode forecasts reaches **0.226 K** mean absolute
error on the 108 held-out traces. The separate models give
**0.243 K** and **0.254 K**. Learning a weight for each
horizon from the other cells gives **0.253 K**. The fitted
blend leads the four reported modal variants at 120 and 150
seconds. The fixed average leads at 180, 210 and 240 seconds.
[Audited base forecasts](stanford-thermal-forecast-findings.md) ·
[Frozen nested method](../../../../successors/stanford-thermal-blend-v1/README.md)

| Forecast time | One mode MAE (K) | Two modes MAE (K) | Fixed average MAE (K) | Fitted blend MAE (K) |
|---|---:|---:|---:|---:|
| 120 s | 0.153 | 0.072 | 0.089 | 0.068 |
| 150 s | 0.162 | 0.097 | 0.100 | 0.087 |
| 180 s | 0.160 | 0.135 | 0.123 | 0.136 |
| 210 s | 0.183 | 0.190 | 0.167 | 0.190 |
| 240 s | 0.243 | 0.254 | 0.226 | 0.253 |

At 240 seconds, the fixed average has lower mean error than
the fitted blend in **14 of 18** groups and lower mean error
than both base models in **8 groups**. Its largest single
error is 1.308 K, compared with 1.235 K for two modes.
Among the 18 traces where the prior full-grid study excludes
one state at ±0.25 K, the fixed average has 0.408 K mean
error, compared with 0.382 K for one mode and 0.523 K for
two. Group and subgroup results remain descriptive.

The outer target has no role in choosing rates or weights.
Each inner validation cell is also absent from its own rate
selection. Changing the late target readings leaves choices
and predictions unchanged for all **108** traces. The audit
reconstructs 1,080 nested modal predictions and checks 540
weight minima at exact breakpoints using the pinned
EN-02 grids. The comparison uses 18 specimens from one
campaign. Sensor acquisition timing, new lots and new
discharge regimes remain to be tested.
[Exact predictions and group outcomes](../../../../successors/stanford-thermal-blend-v1/results/study.json) ·
[Cross-repository replay and audit](stanford-thermal-blend-verification.json)

To reproduce the receipt from the repository root, run
`python3.12 -B tools/verify_stanford_blend_export.py` with
`--replay-python` pointing to an existing Python 3.11 executable
and `--freeze-sha256` and `--study-sha256` set to the receipt pins.
