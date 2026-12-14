# Errors in the early readings amplify in Stanford thermal forecasts

With matched donor conditions at 240 s, the fixed average of one- and
two-mode forecasts has 0.226 K mean absolute error on the archived
readings. A common ±0.05 K bias across the four issue readings raises
its per-trace worst-case mean error to **0.276 K**. Allowing each reading
to vary independently by the same amount raises it to **0.480 K**.
The two-mode model reaches **0.594 K** under the same independent errors.
[Exact intervals by specimen and horizon](../../../../successors/stanford-thermal-prefix-error-v1/results/study.json)

## Forecast at 240 seconds

Each error column is the mean across 108 traces. A worst case chooses
the largest attainable error separately for each trace. The last column
counts traces for which some admissible early perturbation yields an
underprediction greater than 0.25 K. It measures possible errors, so it
does not estimate their frequency under a noise distribution.

| Donor conditions | Forecast | Nominal MAE (K) | Worst MAE with common ±0.05 K (K) | Worst MAE with independent ±0.05 K (K) | Possible cold errors greater than 0.25 K |
|---|---|---:|---:|---:|---:|
| Matched | One mode | 0.243 | 0.293 | 0.496 | 54 |
| Matched | Two modes | 0.254 | 0.304 | 0.594 | 72 |
| Matched | Fixed average | 0.226 | 0.276 | 0.480 | 61 |
| Five other conditions | One mode | 0.410 | 0.460 | 0.665 | 62 |
| Five other conditions | Two modes | 0.429 | 0.479 | 0.794 | 81 |
| Five other conditions | Fixed average | 0.395 | 0.445 | 0.648 | 70 |

At 120 s, two modes have the smallest nominal error in both donor arms.
With independent ±0.05 K errors, the fixed average leads both arms.
For matched donors the respective worst-case means are 0.204 K and
0.191 K. For the other conditions they are 0.222 K and 0.189 K.
At 240 s, the fixed average leads by absolute error and the one-mode
forecast has fewer traces with possible cold errors beyond 0.25 K.

For example, the matched two-mode fit on LFP cell k3 at 2C and 5 °C
predicts 7.355 °C at 240 s. Independent early errors of ±0.05 K can
produce any prediction between approximately 6.173 and 8.537 °C.
The measured late grid value is 6.523 °C. With a common bias,
the forecast shifts by at most 0.05 K in either direction.

## Evidence boundary

The calculation changes only the four issue values and keeps each donor
choice and all late readings fixed. The same perturbed values feed both
modes of the fixed average. The audit reconstructed the fitting equations
in a different basis, verified 44,832 feasible one-mode support vertices,
12,960 forecast intervals and 120 aggregate score cells. The replay and
audit ran in Gitless, network-denied stages using immutable storage JSON.
The native AE-06 unit, replay, ledger, analysis, source-export and FND-01
checks passed separately.
[Method](../../../../successors/stanford-thermal-prefix-error-v1/README.md) ·
[Verification](stanford-thermal-prefix-error-verification.json)

The perturbations apply to the interpolated issue grid. Their magnitudes
are sensitivity inputs. The instrument error distribution, timing effects,
core temperature and transfer to new cells or lots remain unverified.
