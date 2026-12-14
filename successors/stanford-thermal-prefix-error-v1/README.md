# Sensitivity of thermal forecasts to the four issue readings

Keep the verified [Stanford transfer study](../stanford-thermal-transfer-v1/README.md)
and its donor-selected retentions fixed. The two donor arms use matched
conditions or pooled mean loss on the five other conditions. Each of the
108 target traces contributes the same four temperatures at 0, 30, 60 and
90 s. Perturb those readings and refit the prefix. The five subsequent
readings remain fixed for scoring. The budgets are authored sensitivity
values in kelvin. They carry no instrument accuracy claim.

## Exact input boxes

For a common additive bias, the fitted intercept absorbs the bias and
all forecasts shift by exactly the same amount. Foreseeable pointwise
absolute error at radius `d` is then the original absolute error plus `d`.

For independent issue errors, each perturbed reading is in a closed box
of halfwidth `d`. The two-mode model has one normalized signed residual
contrast on the four issue rows. The fit is a linear function of the
four readings, including when that contrast is zero. Its extremal
forecast changes are `±d` times the sum of absolute forecast weights.

For one mode, a triple of issue rows gives an alternating uniform-error
fit. The slope and intercept produced by the triple remain linear in the
readings. A triple is admissible when the residual of the omitted row
has magnitude at most the admissible triple's uniform residual. For
either sign of the latter residual, this is a pair of linear inequalities.
Thus each signed support intersects the box in a polytope. Forecast
extrema occur at its vertices. Enumerate the original box vertices,
intersections of one support boundary with each box edge, and
intersections of both boundaries with two-dimensional box faces. The
half-weight predictor is linear on the same regions and is evaluated
with the **same perturbation** applied to both modal forecasts.

## Evaluation and audit

Each horizon's lower and upper forecast is attainable for its own
perturbation. Take the larger of the two absolute errors and then
average across the 108 traces. This is a per-trace worst-case sensitivity.
The perturbation may differ by trace and horizon. Also count traces
where an admissible perturbation makes the forecast too cold by over
0.25 K. Target values are the archived surface readings, not inferred
core temperatures. The audit reconstructs the alternate power basis,
recomputes feasible support intersections and checks the same exact
intervals and summaries. The study does not refit donor retentions,
model measurement timing, establish a noise distribution or test new lots.
