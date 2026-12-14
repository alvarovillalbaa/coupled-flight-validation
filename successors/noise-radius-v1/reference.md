# Uniform noise boxes for the finite thermal inverse

Last updated: 2026-11-21

This successor retains the [known positive chain](../finite-thermal-inverse-v1/reference.md),
one calibrated 1mW sensor heat step and seven readings at0..6s. All1328 source
cards and their reading enclosures have already been exposed. They are reused
mathematical cases, not independent observations. The blind inverse receives
only the readings, known heat, spacing and error budget. Truth parameters
enter membership checks after acceptance, never inversion or the width gate.

## From readout error to a uniform parameter statement

Let Y* be the ideal seven-vector inside the retained source intervals, and
let an actual measured center Z satisfy |Z-Y*|<=epsilon componentwise. Any
candidate positive chain consistent with |Ycandidate-Z|<=epsilon satisfies
|Ycandidate-Y*|<=2epsilon. Therefore inversion of the source intervals widened
by2epsilon encloses every candidate from every possible such measured center.

For each recovered positive parameter box[L,H], require(H-L)/L<=1/100.
Every pair of compatible parameter values in that box then differs by at most
1% relative to either value. This is a conditional set-membership diameter,
not exact noisy uniqueness, a statistical confidence interval or empirical
coverage. The true synthetic network is included when all model assumptions
hold. Existence is not asserted for every arbitrary independent data vector.
Unknown heat/readout/time gains, physical initialization, ambient drift,
extra modes or heater bandwidth are not covered by this statement.

## Verified preconditioned linear systems

The six increments generate the same3x3 Hankel equation for the monic
Prony polynomial as the parent. Instead of relying on a naive interval
determinant and Cramer divisions, let R be the exact rational inverse of the
midpoint matrix. For a dyadic approximate solution x0, form interval bounds
for E=I-RA and r=R(b-Ax0). Let M>=|E| and z>=|r| componentwise.

If rho=max row sum(M)<1, every matrix in the interval family is nonsingular:
RA=I-E has a convergent Neumann inverse, and R is nonsingular. If a
nonnegative vector d satisfies d>=z+M*d, then every solution obeys

```
x-x0 = E*(x-x0)+r,
|x-x0| <= (I-M)^(-1)*z <= d.
```

The implementation solves(I-M)d0=z exactly, adds2^-300/(1-rho) uniformly,
and rounds radii upward on the shared2^-320 grid. The explicit supersolution
inequality is checked again. The padding is computational, not physical
measurement uncertainty. A separate exact-adjugate reader verifies the
supersolution using rational interval sums rather than the primary Gaussian
solve and rounding path. The same argument encloses the Vandermonde weights.

For the Hankel family, exact Sylvester minors establish midpoint positive
definiteness. Every actual Hankel matrix and the segment from its midpoint
are symmetric and contained in the regular interval family. No eigenvalue
can cross zero along that segment, so every such matrix remains positive
definite. This can succeed even when a naively expanded determinant interval
contains zero. It does not make every unstructured noisy vector a physical
experiment; later positive roots, weights and thermal parameters remain gates.

[Rump, Validated Solution of Large Linear Systems(1993)](https://www.tuhh.de/ti3/paper/rump/Ru93.pdf),
pages1–3, was inspected for interval-system solution sets and the fixed-point
preconditioning context. The argument above is written out locally; no INTLAB
installation, external implementation, formal proof checker or novelty claim
is made. [Batenkov, Decimated generalized Prony systems(2013)](https://arxiv.org/abs/1308.0753)
was read at abstract level only as noisy-Prony context. No full-text result,
sampling theorem or timing improvement is attributed to this experiment.

## Root families and the unchanged positive-chain inverse

The midpoint cubic derivative chooses four test points; only robust interval
polynomial signs certify roots. Alternating signs imply three distinct real
roots for every coefficient vector. Each is bracketed strictly inside(0,1),
and the three intervals must be disjoint. Bisection aims at2^-112 but stops
with a sound sign-separated family when coefficient uncertainty prevents
further refinement. A noisy root family has no reason to be point-sized.
Iteration-budget stopping is likewise acceptable only with the same robust
signs, strict interior domain and disjointness. Its precision is not a sensor
resolution requirement.

Positive weights, logarithmic rate bounds, spectral transfer and the parent's
continued-fraction extraction enclose the six parameters. The global ideal
uniqueness theorem makes this a bound on every matching positive chain in
the stated topology. The independent reader checks both endpoint signs,
preconditioned supersolutions and exponential inequalities for logarithmic
rates, then reconstructs transfer coefficients and parameters. It shares
Fraction,320bit interval primitives, declared source boxes and the written
algebra. Parent448bit signed forward evidence is reopened in place, rather
than relabeled as a new forward-synthesis study.

## Radius search and retained refusals

The uniform radius is epsilon=1e-7/2^nK. Exponents0,1,2,4,..,128 bracket an
accepted radius, then integer bisection selects an adjacent rejected/accepted
pair within that bracket. At most17 trials are allowed per card. Every
compact trial records status, reason, width and the full result digest; the
entire accepted certificate is retained. Exact primary replay recomputes all
trial results and hashes. The independent auditor checks the search trace
and the accepted uniform box; an algorithm refusal is never promoted to an
independent impossibility proof.

Every smaller epsilon inherits the accepted box by inclusion, without an
assumption that this implementation's acceptance predicate is monotone.
The adjacent doubled radius's rejection does not prove the largest possible
radius, intrinsic noise tolerance or minimum sensor precision. At the
registered ceiling, no larger radius is claimed. If the search cap is
exhausted, the card remains unresolved. The original2656 positive-error
refusals,1328 zero-error inverses and all old alias roles remain unchanged.

These numerical sufficient radii are conditional design information for an
authored linear network. No physical readout/heat/clock calibration, installed
topology validation, component transfer, aircraft admission, hardware action,
publication or recovered-laptop merge follows.
