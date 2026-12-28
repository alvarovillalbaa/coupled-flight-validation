# Opposite heat trials with a common clock drift

The [fixed schedule study](../thermal-common-readout-v1/README.md)
allows an independent polynomial bias in each equilibrium-reset run.
This successor keeps its pulse catalogue and compares two trials of
the same schedule with opposite signs. One polynomial bias applies
to the entire absolute read clock. A second arm also permits an
arbitrary offset jump at the start of the second trial. The runs
have either zero intervening clock gap or a gap of one run duration.
The model stipulates equilibrium at both starts.
[NIST, drift-eliminating calibration designs](https://itl.nist.gov/div898/handbook/mpc/section3/mpc3312.htm)

For two thermal hypotheses, write their temperature gap across
the joined read times as a vector `g`. Every allowed bias
difference belongs to the column space of a polynomial design
matrix `X`, with the optional second-run indicator. Two noisy
read vectors can coincide if that space lies within an
infinity-norm distance of `2e` from `g`, where `e` is the
error halfwidth of each read. The condition includes equality
because the read intervals are closed.

The exact distance is the largest absolute weighted gap over
weights that annihilate the columns of `X` and have L1 norm at
most one. A nonzero extreme weight has minimal support. In
fact, a supporting submatrix with a nullity above one admits
a nonzero perturbation that preserves the support's signs and
weighted norm, contradicting extremality. Each minimal support
can be extended to a full-rank set with one extra row. Its
cofactor vector gives that contrast. The solver enumerates those
sets and bounds their weighted gaps with directed integer
intervals. An independent solver enumerates minimal supports
by elimination and computes complete chronological histories.

Opposite signs reverse the thermal deviation about the same
equilibrium under the linear model. An independent polynomial
in each run gives the same radius as one run of that schedule.
This control is recomputed alongside the two common-clock arms.
The 553 nominal all-duration exclusions and 1,328 high-error
exclusions carry forward from the amplitude certificates.

The read times and heat inputs are specified exactly in the model.
Achievable equilibrium resets, sensor drift across real trials
and unknown thermal parameters remain unverified.
