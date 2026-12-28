# Long-horizon limits on sensor-only thermal identification

At a 1 mW peak and a reading error of 10⁻⁷ K, the 1,328 original bath
conductance alternatives all become distinguishable. Each earliest
separation time lies in a one-second bracket. Across all cards those
brackets run from **154 to 743 seconds**. For every card, a constant
positive input attains the greatest separation possible under the
same peak limit. If the error is 10⁻⁴ K, both alternative pairs
remain ambiguous at every finite horizon on all 1,328 cards.
[Derivation and assumptions](../../../../successors/long-horizon-thermal-v1/README.md)

| Reading error bound (K) | Changed parameter | Some finite horizon separates | All finite horizons ambiguous | Unresolved |
| ---: | --- | ---: | ---: | ---: |
| 10⁻⁷ | Bath conductance | 1,328 | 0 | 0 |
| 10⁻⁷ | Core heat capacity | 528 | 443 | 357 |
| 10⁻⁴ | Bath conductance | 0 | 1,328 | 0 |
| 10⁻⁴ | Core heat capacity | 0 | 1,328 | 0 |

The exact critical peak for a conductance pair is twice the error
bound divided by its steady gain difference. A finite experiment
can separate the pair only above that peak. Across the cards the
critical peaks are about **56.0–224.0 µW** at 10⁻⁷ K and
**56.0–224.0 mW** at 10⁻⁴ K. At the smaller error and the reference
power, each new lower time endpoint is still ambiguous for every
signed waveform, even under adaptive sampling. The upper endpoint
is separable by the constant step. The new lower endpoints are
about 1.56–5.86 times their earlier polynomial threshold upper
endpoints. [Exact brackets and power thresholds](../../../../successors/long-horizon-thermal-v1/results/study.json) ·
[Summary ranges](long-horizon-thermal-analysis.json)

For core capacity, the sensor impulse difference changes sign.
The integral of its absolute value equals twice the peak of a
positive convolution. The two analytic bounds on that peak certify
the outcomes in the table. The 357 unresolved lower-error cases
need closer peak bounds to decide whether longer experiments help.
The separation results refer to the original two alternatives
with a 1.01% change in one parameter. Recovering all six unknown
parameters within a joint diameter remains open.

The audit reconstructed 1,328 steady gains and moment calculations
and checked 2,656 duration endpoints with a separately implemented
signed matrix exponential. The first development check passed integer
times into an audit function that expects rational times. The
adapter was corrected and the rejected check retained before the
full calculation was frozen. Both scientific artifacts reproduced
exactly on Python 3.11 and 3.12. The peak limit applies throughout and
the successor places no cumulative heat cap. Physical calibration
and qualification remain open.
[Independent audit](../../../../successors/long-horizon-thermal-v1/results/audit.json) ·
[Retained development check](long-horizon-thermal-development.json) ·
[Verification](long-horizon-thermal-verification.json)
