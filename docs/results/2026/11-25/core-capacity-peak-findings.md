# Critical power and first separation for core heat capacity

All **357 previously open core-capacity pairs** are resolved in the
registered thermal model. At a 1 mW peak and a pointwise error of 10⁻⁷ K,
**247** of those pairs can be separated in finite time and **110** remain
ambiguous at every finite horizon. The tested alternatives change only
the core heat capacity by 1.01%. [Method and proof](../../../../successors/core-capacity-peak-v1/README.md)

| Reading error bound (K) | Some finite horizon separates with signed heat | Every finite horizon ambiguous | Unresolved |
| ---: | ---: | ---: | ---: |
| 10⁻⁷ | 775 | 553 | 0 |
| 10⁻⁴ | 0 | 1,328 | 0 |

The 775 first separating times at 10⁻⁷ K each lie within an interval
of one second. Their extent is **141–4,377 s** across the cards. The
lower endpoint of each interval still permits common midpoint readings
for any waveform satisfying the peak limit, even with adaptive
sampling. The upper endpoint carries an explicit separating input.
At 10⁻⁷ K the critical peak powers span approximately **0.109–215.009 mW**
across the different cards. The width of each individual directed
power interval is less than 7.01 × 10⁻⁸ of its lower endpoint.
[Complete brackets](../../../../successors/core-capacity-peak-v1/results/study.json) ·
[Exact ranges](core-capacity-peak-analysis.json)

## When the heat input cannot change sign

Let q be the step difference and M its maximum. For nonnegative input
at a peak P, each of the positive and negative parts of the impulse
difference contributes at most P times M in absolute magnitude. They
enter the same terminal difference with opposite signs. A constant
positive step attains P times M when the reading is taken at the mode.
The critical peak is therefore twice the signed-input critical peak.
The same limit holds for input constrained to the opposite sign.

At the 1 mW peak and the smaller reading error, **467** pairs separate
with a constant positive step. Another **308** can separate only if the
input takes both signs. The other **553** remain ambiguous with either
input class. The single-switch witnesses for those 308 pairs satisfy
the signed peak constraint in the model. The comparison assumes no
limit on cumulative heat. [Exact counts](core-capacity-peak-analysis.json)

The audit independently verified 2,656 mode signs, 1,328 maximum
enclosures and 1,550 time inequalities. It computed the full step
state using a signed Taylor method and recovered the impulse
difference from the sensor heat balance. The primary and audit
artifacts reproduced exactly in Python 3.11 and 3.12.
The existing simulator, protocol and analysis also replayed in
a separate, Git-free source export with socket construction denied.
[Native source replay](core-capacity-peak-source-export.json)

These results settle the registered pair tests at the two error
budgets. Joint recovery of the six parameters, physical measurement
noise and actuator calibration remain open.
[Independent audit](../../../../successors/core-capacity-peak-v1/results/audit.json) ·
[Verification](core-capacity-peak-verification.json)
