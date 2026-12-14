# Core-capacity discrimination with unknown linear sensor drift

The [constant-offset predecessor](../thermal-offset-cancellation-v1/README.md)
compares pairs under one unknown offset per hypothesis. This successor
adds an unknown drift slope. Each hypothesis permits a separate affine
sensor bias throughout its readings, with the inherited hard error
bound of ±ε at each read.

An unbounded affine bias can absorb any gap at two distinct times. For
three equally spaced times, let the model gaps be `g₁, g₂, g₃` and
use `D = (g₁ − 2g₂ + g₃)/2`. The contrast annihilates both affine terms.
Its weights have absolute sum 2. The difference of the hypotheses'
reading errors can contribute any value in `[−4ε, 4ε]`. The kernel
of the contrast on three samples consists exactly of affine sequences.
The observation sets therefore separate exactly when `|D| > 4ε`.

Use the inherited balanced terminal waveform, its negative, and the
original waveform in sequence. Two equal zero-power waits make the
three ending read times equally spaced. Each block has zero net heat
and carries over the actual modeled state. For unit-power gap `G`
at a block end, and residuals `H` and `J` from that block after
one and two read intervals, the three gaps per watt are
`G, H − G, J − H + G`. The normalized contrast is `2G − 3H/2 + J/2`.
Both tails tend to zero by stability of the inherited thermal system.
Every calibrated terminal witness with `P G > 2ε` therefore gives
a finite three-read design under affine drift. Where the inherited
all-duration impulse bound puts every gap within ±2ε, the two
hypotheses can share each reading using zero bias and allowed errors.
That obstruction applies at both inherited error budgets and to
arbitrary sample counts within the same model and peak limit.

For comparison, if each of two hypotheses instead bounds its drift
slope magnitude by `d`, the two-reading separation threshold becomes
`4ε + 2d Δt`. On the archived two-block waveforms, the excess
above `4ε` divided by `2 Δt` is the critical slope magnitude
in K/s. Equality permits overlap. The registered grid compares
these fixed witnesses under the two-reading rule.

The three-block timing calculation tests the registered wait roster
on the inherited terminal waveform for each pair. The resulting
completion times bound feasible runs in this family. Earliest times
across other waveforms and validation of physical sensor drift
remain open.
