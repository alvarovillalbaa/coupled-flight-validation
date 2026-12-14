# Canceling unknown sensor offset in a three-node thermal test

The [calibrated terminal study](../balanced-heat-timing-v1/README.md)
compares 1,328 modeled pairs with the same core-capacity change and a
1 mW signed sensor-port limit. This successor allows an arbitrary
constant additive offset, with one offset per hypothesis across
both readings. Each reading has its own error bounded by epsilon.

The two observations share a possible pair of readings exactly
when the difference of the two model gaps is at most 4 epsilon in
absolute value. To see this, each reading's gap constrains the
difference of offsets to an interval with radius 2 epsilon. Their
intersection is nonempty exactly when their centers differ by at
most 4 epsilon. A reading at thermal equilibrium has zero model
gap. Pairing it with one terminal reading therefore doubles the
old 2-epsilon discrimination threshold.

The parent upper bound on the magnitude of any gap with bounded
heat is twice the unit-step peak times peak power. It rules out a
gap spread above 4 epsilon whenever the pair failed the
calibrated-terminal test for all durations. The optimum balanced
terminal gain approaches the same magnitude bound. To construct
an initial-reference witness, choose a lag near the step-gap mode.
Use negative power on the lag interval of length half the horizon
beginning there, and positive power elsewhere. This gain approaches
twice the step value at the chosen lag. The inherited exact window
optimizer then brackets the first separating time where supported.

For pairs with a calibrated terminal witness, keep that waveform
as the first balanced block. After an optional zero-power wait,
apply its sign reversal as a second block. Both read times have
zero net input heat. If the first block creates gain G, the second
read has gain H − G, where H is the residual first-block contribution
evaluated at the second time. The contrast is 2G − H. Stability
makes H tend to zero as the wait grows. Any first-block separation
strictly above 2 epsilon eventually yields a two-read separation
strictly above 4 epsilon. Exact certificates include this residual
heat. The constructive wait trials give upper times for this
registered waveform family.

Both experiments use a stable common offset across reads. Drift,
gain calibration, exact reset, heater electronics and real
measurements are outside this model.
[Temperature calibration and measurement uncertainty](https://www.itl.nist.gov/div898/handbook/pmd/section1/pmd133.htm)
