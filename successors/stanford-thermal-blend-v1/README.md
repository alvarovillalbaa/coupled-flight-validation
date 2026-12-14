# Selecting a thermal forecast blend on other cells

The [held-out modal study](../stanford-thermal-forecast-v1/README.md)
finds that the second mode improves early forecasts but does worse
at 240 seconds on average. Test one mixing weight at each horizon
using only other cells from the same model, chamber and rate group.
The targets, base forecasts and issue prefixes stay fixed.

Each of the five donors in an outer holdout is itself held out
while the remaining four choose its two modal rate sets. Rate
selection uses the same pooled absolute forecast loss and candidate
grid as the parent. Fit the validation donor's one- and two-mode
forecasts to its four early readings. The five out-of-sample donor
predictions then determine a blend separately at each horizon.

If the two predictions on donor `i` are `a_i` and `b_i`,
the mixed prediction is `a_i + w*(b_i-a_i)`. With observed late
reading `y_i`, a row with unequal predictions contributes
`abs(b_i-a_i) * abs(w-(y_i-a_i)/(b_i-a_i))` to the objective.
Equal predictions contribute constant loss. The smallest weighted
median of the five ratios, clipped to [0,1], is a minimizing
weight. If all predictions coincide choose zero. Freeze the tie
rule before running any blends.

Apply the fitted weight to the outer specimen's archived base
predictions and compare it with both base models and their simple
average. The audit reconstructs candidate predictions in power
coordinates and verifies the weight by evaluating the exact loss at
every breakpoint. The roster reuses 18 cells across conditions.
Performance at new conditions, physical sensor timing and lots
outside this campaign remain open.
