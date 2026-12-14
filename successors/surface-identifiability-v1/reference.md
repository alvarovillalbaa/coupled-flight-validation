# What a surface trace identifies

This study isolates the unchanged native two-node thermal topology. Let `C>0`
be total capacity (J/K), `alpha=3/5` its fixed core fraction, `k>0` the internal
conductance (W/K), and `h>0` known, constant convection (W/K). Temperatures `c,s`
are rises above a constant ambient. The prescribed, known heat `q(t)` enters
the core; both initial rises are zero:

`alpha*C*c' = q-k*(c-s)`

`(1-alpha)*C*s' = k*(c-s)-h*s`.

Eliminating the core gives `A*s''+B*s'+h*s=q`, where

`A=alpha*(1-alpha)*C^2/k`, `B=C+alpha*C*h/k`.

Thus the zero-state surface transfer function is `1/(A*p^2+B*p+h)` in the
Laplace coordinate `p`. With the fixed split, the same exact coefficients admit
capacity roots of `C^2-B*C+h*A/(1-alpha)=0`. The other positive root and its
conductance are `C_partner=alpha*C*h/k`, `k_partner=k*(C_partner/C)^2`.
The map is an involution. Except at `k=alpha*h`, both parameter members are
distinct and have identical surface response to every admissible prescribed
heat input under these assumptions. No number of such first-h surface samples
can select one branch. This is a two-branch ambiguity, not an infinite family.

At the inverse fold the roots coincide. For a chosen branch and h/A fixed, the
relative capacity sensitivity to B is `(r+1)/abs(r-1)`, where `r=k/(alpha*h)`.
This local condition number does not resolve which branch applies. Authored
independent A/B error rectangles are checked exactly for real-root support;
their bounds are sensitivity assumptions, not instrument confidence intervals.

A known nonzero step supplies core initial slope `q/(alpha*C)`. Distinct pair
members have different slopes. Relative slope-error intervals are strictly
disjoint only below `abs(r-1)/(r+1)`; contact counts as overlap. At zero heat,
both initial slopes are zero and give no information. Actual finite-bandwidth
temperature measurements do not supply an exact derivative at step onset.

Alternatively, two distinct independently known cooling coefficients provide
`B1=C+alpha*C*h1/k`, `B2=C+alpha*C*h2/k`. Their intercept and slope determine
`C=(h2*B1-h1*B2)/(h2-h1)` and `k=alpha*C/((B2-B1)/(h2-h1))` uniquely for a
compatible positive model. A second experiment must keep the same C/k pair;
remapping the partner at each h would change the candidate physical system.
With only independent relative B errors epsilon and exact h, the capacity
interval has radius `epsilon*(h2*B1+h1*B2)/abs(h2-h1)`. Negative lower bounds
are retained as lack of positive-capacity support, not physical negative mass.

Numerical probes reuse the native C=1800 J/K, k=6/12/24 W/K conductance views
and authored ratios around the inverse fold. The two rational h holds idealize
the native velocity-dependent convection at 0 and 3 m/s. Direct native-RHS
checks measure the small binary-arithmetic difference separately. These are
invented parameter alternatives; the paired capacities are not measured cells.

Primary RK4 tracks both nodes and rejected heat. The independent check solves
the eliminated scalar ODE analytically for each affine heat segment using
Decimal80 exponentials and reconstructs the core from
`c=(1+h/k)*s+((1-alpha)*C/k)*s'`. Surface transfer identities are exact rational
statements; numerical trajectory agreement is a separate verification. Reported
peaks and pair differences use the declared sample times, not continuous bounds.

The original full simulator computes heat from temperature-dependent electrical
losses and h from motion. Those feedbacks, time-varying cooling, uncertain heat,
unknown initial states or independent electrical channels can change the inverse
problem. No global equivalence of the full simulator is claimed here. The work
informs a future measurement design; it does not calibrate the original card.

As context, the inspected [Richardson and Howey paper abstract (2015)](https://arxiv.org/abs/1501.06160v1)
describes core/surface estimation using electrical impedance and independent
thermocouple validation. This study imports no experimental values or estimator
from that paper and claims no new general thermal-identification theorem. Its
specific pair map follows the local topology and fixed split above.
