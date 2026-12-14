# Transfer of thermal forecast rates across test conditions

The [held-out cell study](../stanford-thermal-forecast-v1/README.md)
selects one or two retentions from other cells in the same model,
chamber and discharge-rate condition. This successor retains the
same rate grid and fits signed amplitudes to the first four surface
temperatures of the target trace. It changes the conditions in which
the donor cells were measured.

All six condition records of the target cell are absent from rate
selection. Donor cells have the same model as the target cell. For
each of the 108 target traces, use the following donor conditions.

| Arm | Donor conditions | Traces per target |
|---|---|---:|
| Matched | Same chamber and rate | 5 |
| New chamber | Other chamber, same rate | 5 |
| New rate | Same chamber, both other rates | 10 |
| New chamber and rate | Other chamber, both other rates | 10 |
| Other conditions, mean | Every condition except the target's | 25 |
| Other conditions, minimax | Same five conditions as the preceding arm | 25 |

Select rates by mean donor absolute error across the five target
times. The minimax arm minimizes the largest mean error among the
five donor conditions and breaks ties by pooled donor error. Exact
ties use the original order of the rate grid. The fixed average of
the two modal forecasts uses their selected rates and equal weights.
All target forecasts take the same early readings.

The audit solves the prefix optimizations using power coordinates,
independently constructs the donor roles and rechecks every exact rate
choice. It changes all six late traces of each held-out cell to check
that the choices and target forecasts stay fixed. It also recovers
the previously published matched modal predictions and fixed averages.

Absolute errors and temperature underprediction at 240 s are
descriptive on the same 18 specimens. Each specimen appears across
conditions. The study does not estimate population coverage, sensor
timing error or the behavior of another cell model or production lot.
