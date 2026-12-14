# Single-parameter finite-reading obstruction

Each card specifies capacities `Cc, Cs, Cm` in J/K and conductances
`k, g, h` in W/K. The state consists of core, surface and sensor rises
`c, s, m` in K. The heat step `q`, in W, enters the sensor.

```text
Cc c' = k(s-c)
Cs s' = k(c-s) + g(m-s) - h s
Cm m' = q + g(s-m)
```

Let `P(t) = exp(A t)` for the homogeneous temperature matrix `A`. Its
off-diagonal entries are nonnegative and its row sums are nonpositive.
With a sufficiently large positive `lambda`, `I+A/lambda` is
nonnegative with row sums at most one. The exponential is a
Poisson-weighted sum of its powers, so every entry of `P` lies in
`[0,1]`. This applies to the original and either modified matrix.
The step gives `T' = (q/Cm) P(t) e_m` and each rise is nondecreasing.
The core follows a positive exponential convolution of the surface
with total weight at most one, giving `0 <= c <= s`.

Using `P'=P A`, `P_sm' = (g/Cs) P_ss - (g/Cm) P_sm <= g/Cs`.
Integrating twice yields `s(t) <= (q/Cm)(g/Cs)t²/2`. Also
`(P_ms+P_mc)' = (g/Cm)P_mm - ((g+h)/Cs)P_ms <= g/Cm`,
so `P_ms <= (g/Cm)t`. The equation
`P_mc' = (k/Cs)P_ms - (k/Cc)P_mc` gives
`P_mc <= (g/Cm)(k/Cs)t²/2`. The last two bounds hold for each
modified propagator with its own diagonal entries.

Let `a=10101/10000`. Variation of constants with the modified
propagator maps the difference of the matrices applied to the original
state to the original-minus-alternative rise difference. For
`Cc -> a Cc` the forcing is at the core and equals
`(1-1/a)(k/Cc)(s-c)`. For `h -> a h` it is at the surface and
equals `(a-1)(h/Cs)s`. Both are nonnegative. Integrating the bounds
above gives the following caps on the sensor difference in K.

| Change | Cap on original minus alternative |
| --- | --- |
| Core capacity | `(1-1/a) q g² k² t⁵ / (120 Cc Cs² Cm²)` |
| Bath conductance | `(a-1) q g² h t⁴ / (24 Cs² Cm²)` |

The core integral of `(t-u)² u²` is `t⁵/30`, with two factors of
`1/2` from the propagator and surface bounds. The bath integral of
`(t-u)u²` is `t⁴/12`, with one factor of `1/2` from the surface
bound. All quantities are exact rationals in the program. The thermal
network representation has general background in
[Aubrey Jaffer's thermal simulation notes](https://people.csail.mit.edu/jaffer/Work/thermal).
The perturbation derivation here is specific to the frozen chain.

For an old sensor enclosure `[l,u]` and a difference in `[0,D]`,
the original and modified rises lie in `[max(0,l-D),u]`. The printed
center is the midpoint of this interval. The largest of the seven
halfwidths is the certified error needed by this construction. Budget
equality permits a common observation. The two settings differ by
`101/10000` relative to the smaller setting in the named coordinate,
which exceeds the allowed `1/100` interval diameter. A common
observation therefore precludes a uniform guarantee for that coordinate
even with the other five parameters given.

Use the original 1 mW step and readings at 0 through 6 s. The error
bound is pointwise deterministic and common in magnitude across
readings. The fourth- and fifth-power time dependences concern the
analytic caps. The inherited reading enclosure widths also contribute
to the witness radii. The analysis keeps all source cards and retains
the inherited common-scale outcomes as a separate comparison.
