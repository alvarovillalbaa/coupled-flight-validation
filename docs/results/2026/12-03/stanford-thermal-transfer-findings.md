# Thermal forecast transfer across chambers and discharge rates

The two-mode model's 240 s mean absolute error increases from
**0.254 K** with matched donor conditions to **0.410 K** when the
discharge rate changes, **0.475 K** when the chamber changes and
**0.503 K** when both change. The change is smaller at 120 s.
The best tested fixed average without matched donor conditions reaches
**0.395 K** at 240 s by pooling all five other conditions. The
matched-condition average gives **0.226 K**.
[Pinned forecasts](../../../../successors/stanford-thermal-transfer-v1/results/study.json)

| Donor conditions | Two-mode MAE at 120 s (K) | One-mode MAE at 240 s (K) | Two-mode MAE at 240 s (K) | Fixed average MAE at 240 s (K) |
|---|---:|---:|---:|---:|
| Matched | 0.072 | 0.243 | 0.254 | 0.226 |
| Other chamber, same rate | 0.090 | 0.523 | 0.475 | 0.480 |
| Same chamber, other rates | 0.081 | 0.491 | 0.410 | 0.434 |
| Other chamber and rates | 0.091 | 0.548 | 0.503 | 0.517 |
| Five other conditions, mean donor loss | 0.084 | 0.410 | 0.429 | 0.395 |
| Five other conditions, minimax donor loss | 0.082 | 0.491 | 0.453 | 0.445 |

With the same five donor conditions, minimax rate selection reduces
the largest absolute error of the fixed average from **3.483 to
3.113 K** at 240 s. Its largest temperature underprediction increases
from **1.195 to 1.829 K**, and its mean error increases from 0.395 to
0.445 K. In the two-mode comparison with both conditions changed,
the number of traces with underprediction greater than 0.25 K
increases from 22 to 37 out of 108.

All six condition records of each target cell were excluded from
rate selection. The target model still uses its own four early
temperatures through 90 s. The audit independently reconstructed
29,916 prefix solves and 1,296 rate selections, changed the held-out
cell's late readings and recovered all matched forecasts. The
storage grid and its verification were supplied as immutable JSON.
[Frozen method](../../../../successors/stanford-thermal-transfer-v1/README.md) ·
[Cross-repository verification](stanford-thermal-transfer-verification.json)

The donor strategies use different numbers of available conditions.
These comparisons describe their performance in the archived campaign
of 18 cells and three battery models. Physical sensing uncertainty,
new production lots and calibration for other cell models remain open.
