# Bounded slope forecasts on held-out Stanford cells

At 240 s with matched donor conditions and independent ±0.05 K errors in the four early readings, a bounded four-reading slope reaches **0.453 K** mean worst-case absolute error. The fixed average of one and two thermal modes gives **0.480 K** on the same 108 traces. The four-reading fit lowers the largest error from **1.521 to 1.174 K** and lowers mean worst-case error in **12 of 18** groups. It permits underprediction beyond 0.25 K on **63** traces, compared with **61** for the fixed average and **54** for the one-mode forecast. [Measurement campaign](https://doi.org/10.1016/j.dib.2021.106894)

Each forecast uses the target cell's first four temperatures through 90 s. It uses no later target reading. The newest reading anchors the forecast. A slope from either the last two readings or a four-reading least-squares line is multiplied by a bounded continuation factor. The factor is fit separately at each horizon on the other cells of the same model. Matching chamber and discharge rate gives five donor records. Pooling the five other conditions gives 25. The nominal fit assumes exact issue readings. The robust fit minimizes donor worst-case absolute error at an independent 0.05 K half-width.

## Forecast at 240 seconds

The stress columns use the maximum absolute error attainable independently for each trace. They average those maxima over the complete cohort. Underprediction counts are a possibility statement under the registered error box, with no associated probability.

| Donor conditions | Forecast | Nominal MAE (K) | Worst mean at ±0.05 K (K) | Possible underprediction >0.25 K |
| --- | --- | ---: | ---: | ---: |
| Matched | One mode | 0.243 | 0.496 | 54 |
| Matched | Two modes | 0.254 | 0.594 | 72 |
| Matched | Fixed average | 0.226 | 0.480 | 61 |
| Matched | Last two, robust fit | 0.331 | 0.737 | 83 |
| Matched | Four readings, nominal fit | 0.226 | 0.455 | 61 |
| Matched | Four readings, robust fit | 0.238 | **0.453** | 63 |
| Five other conditions | Fixed average | 0.395 | 0.648 | 70 |
| Five other conditions | Four readings, nominal fit | 0.403 | **0.627** | 68 |
| Five other conditions | Four readings, robust fit | 0.406 | 0.629 | 68 |

The matched four-reading robust fit changes the 240 s continuation factor on 28 of 108 traces compared with the nominal fit. Its reduction in mean worst-case error is 0.0018 K over the nominal slope fit and 0.0263 K over the fixed modal average. When training uses other conditions, adding the penalty raises the stressed error by 0.0023 K relative to the nominal slope fit. At 120 s with matched conditions and the same stress, the robust four-reading slope gives 0.158 K, the fixed modal average 0.191 K and two modes 0.204 K. The four-reading slope has a smaller independent-noise amplification than the last-two slope at every positive continuation factor. The table shows how that translates into different tradeoffs for mean error and possible cold errors. [Earlier modal bounds](stanford-thermal-prefix-error-findings.md) · [Frozen complete comparison](../../../../successors/stanford-thermal-rate-v1/results/study.json)

The independent audit checks all 216 donor pools, 4,320 exact fit minima, 7,560 affine forecasts and 7,600 group-and-horizon score cells. Replay and audit reopen only pinned files in network-denied Gitless stages, with the EN-02 source supplied as JSON. The audit rejects a rehashed result with an altered slope. Native AE-06 replay, analysis, unit checks and FND-01 validation passed separately. [Protocol](../../../../successors/stanford-thermal-rate-v1/README.md) · [Verification](stanford-thermal-rate-verification.json)

These are retrospective scores against measured surface-temperature grids. The issue error radii are prescribed sensitivity cases. Sensor precision, timing, core temperatures, transfer to new batches and thresholds for operational use remain unverified.
