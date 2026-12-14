# Long-horizon separation of the two thermal alternatives

This successor keeps the known three-node chain, the original 1.01%
single-coordinate changes, and the original sensor-only input and readout.
It limits the absolute input power but allows any finite duration. The
reading-error bound is deterministic and applies independently at each
observation. The analysis compares the two original alternative pairs
on all 1,328 cards. [Parent model](../excitation-obstruction-v1/reference.md)

## Bath conductance

Write C for the diagonal matrix of thermal capacities and L for the
grounded thermal conductance matrix. For any Laplace variable s, the
thermal transfer matrix is R(s) = (s C + L)⁻¹. Use indices c, srf and m
for the core, surface and sensor. When h grows to h′, subtracting the
two inverses gives the sensor-to-sensor transfer difference

    R_mm − R′_mm = (h′ − h) R_m,srf R′_srf,m.

Each cross transfer has a nonnegative impulse response from the
positive thermal dynamics. Their convolution is positive for every
positive lag. For a signed heat input bounded by P, the largest
separation at time T equals P times the integrated difference of
the two impulse responses through T. A constant positive step
attains it and its magnitude increases strictly with T. At zero
frequency the exact integrated difference tends to 1/h − 1/h′
because the two cross transfers have steady gains 1/h and 1/h′.

A common reading is possible until the separation strictly exceeds
2ε. Thus the exact all-horizon critical peak for this pair is

    P_critical = 2ε / (1/h − 1/h′).

At or below this peak, all finite experiments remain ambiguous.
Above it, the positive step separates the pair at some finite time.
The lower endpoint of each numerical duration bracket still admits
the same reading, and the upper endpoint gives disjoint readings.
The midpoint construction from the parent extends the lower claim
to finite adaptive experiments.

## Core heat capacity

Changing only Cc by ΔCc multiplies the inverse difference by s:

    R_mm − R′_mm = s ΔCc R_mc R′_cm.

Write q(t) for the impulse response of ΔCc R_mc R′_cm. The
difference of the sensor impulses is q′(t). Each cross transfer
has the constant numerator kg and the cubic denominator det(s C + L).
Its poles are negative because the grounded symmetric conductance
matrix is positive definite under capacity scaling. Normalizing by
the DC gain gives a convolution of three exponential densities.
Consequently q is a positive multiple of a convolution of six
exponentials with support on nonnegative time. It is log-concave
and hence unimodal. The total integral of |q′| is exactly twice its
maximum. Signed heating with magnitude at most P can attain the
finite-horizon integral of the absolute impulse difference by
matching its sign in reversed time. The all-horizon gain for the
pair is therefore 2 max q. [Prékopa on log-concavity](https://acta.bibl.u-szeged.hu/14411/1/math_034_335-343.pdf)

The mass M of q is ΔCc/h². Its normalized mean μ is the sum of
the two traces of L⁻¹ C. A normalized density bounded by H has
mean at least 1/(2H), by integrating its survival probability
above max(0,1−Ht). This gives a lower gain bound M/μ. For the
upper bound, each model's slowest pole has rate at most h divided
by its total capacity, by the Rayleigh quotient on uniform
temperature. If the two slow rates are λ and ν, the convolution
of those exponential densities is bounded by
λν t exp(−min(λ,ν)t), whose maximum is max(λ,ν)/e. Convolution with
the four remaining normalized densities cannot increase the
supremum. If C_total denotes total capacity before the change,
the resulting gain enclosure is

    M/μ ≤ 2 max q ≤ 2 M h/(e C_total).

A truncated positive series gives the directed lower bound on e
used in the upper endpoint. These closed brackets do not assume
that the slow rates are equal or that the other four modes vanish.

The primary bath step calculation uses positive uniformization and
outward fixed-point matrix powers. An independent signed
Taylor calculation checks both time endpoints. The audit gets
the steady difference and the core moments from the transfer
polynomials. The results concern only the two named alternatives
and this single sensing port. Measuring all parameters to a target
diameter and calibrating a real sensor remain separate questions.

Replay `run.py replay --freeze-sha256 HASH` using the freeze
digest in the [verification receipt](../../docs/results/2026/11-25/long-horizon-thermal-verification.json).
