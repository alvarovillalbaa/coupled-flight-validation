# A necessary noise barrier for a calibrated thermal chain

This successor asks one question left open by the positive-radius study: can
finite reading error itself prevent a uniform 1 % parameter-box diameter,
even with known heat and perfect arithmetic? All old outcomes are exposed.
The full cohort runs only after a local source freeze, not external registration.

The unchanged model, with rises c,s,m above a fixed ambient, is

    Cc c' = -k(c-s)
    Cs s' = k(c-s)-h s-g(s-m)
    Cm m' = q+g(s-m).

All six parameters are positive constants. Capacities have units J/K,
conductances W/K, q W, time s, and rises K. Known actual q=1mW is applied to
the sensor at time zero. Placement, topology, clock, gain and zero physical
initial rises are assumed. The inverse domain has no prior fixing h or any
other capacity/conductance. The fixed ambient itself is never multiplied.
The previous allowance for an additive readout offset cannot remove this
counterexample: choose the same zero offset for the two admissible models.

## Exact response scaling under the same calibrated heat

Write C T' + L T = e_m q, with C diagonal and L the symmetric thermal
stiffness matrix. Replace every capacity and conductance by s times itself.
Then C2=s C and L2=s L. Substitution gives T2(t)=T(t)/s for the same input and
zero initial rises. Equivalently, A=-C^-1 L is unchanged while b=C^-1 e_m q
becomes b/s. The linear initial-value problem is unique. No rescaled clock,
unmetered heat, unknown readout gain, fitting or new numerical integration
is used. A positive step in this passive chain has nonnegative rises.

Thermal RC network context was checked in Aubrey Jaffer's primary
[Scheme for Thermal Simulation](https://people.csail.mit.edu/jaffer/Work/thermal)
on 2026-11-22. That author's page describes lumped thermal masses and
resistive exchange; the exact scaling and inference bounds here are explicit
local algebra, not results attributed to that discretization or to MIT.
No novelty or physical adequacy claim follows.

## Uniform boxes and the strict threshold

The target is a positive axis-aligned interval box with (H-L)/L <= delta on
each parameter, delta=1/100. If both theta and s theta belong to a box, then
H>=s theta_i and L<=theta_i imply H/L-1>=s-1 for each of its six coordinates.
Thus s>1+delta rules out the target box. Equality is deliberately excluded.
This criterion concerns interval diameter, not a point estimator's relative
error; two points 1.01 % apart can have a common estimate within 1 % of each.

Let y be the exact seven nonnegative sensor readings and M=max_j y_j>0.
For the midpoint center of y and y/s, the smallest common maximum residual
is M(s-1)/(2s). It is strictly increasing in s. Therefore its infimum over
s>1+delta is B=M delta/[2(1+delta)] = M/202. If epsilon>B, a strict pair
exists. At epsilon=B the strict threshold is unattained and this argument
does not refute the <=delta requirement. For epsilon<B it provides no
positive identification claim: other directions can be much less observable.
Any uniform guarantee for all centers within epsilon of this source is
therefore impossible for epsilon>B, within this unrestricted positive domain.

## Literal witnesses from retained rational intervals

The old signed forward audit encloses each ideal y_j in [lo_j,hi_j]. For
s>1, a rational center c_j=(hi_j+lo_j/s)/2 with covering radius
r_j=(hi_j-lo_j/s)/2 encloses both the entire original interval and its
scaled interval. The independent checker evaluates all four endpoint
distances. It checks that every r_j<=epsilon, rather than treating loose
interval overlap as a witness for two unknown exact values.

When hi_j>2epsilon the inequality is equivalent to
s<=lo_j/(hi_j-2epsilon); otherwise that coordinate imposes no upper bound.
The protocol chooses a strict admissible s below the minimum cap when it
can, otherwise keeps NOT_REFUTED_BY_COMMON_SCALE. The latter status means
only that this construction has not supplied a refutation. A separate
scale 10101/10000 probe supplies a witness and literal epsilon for every card.
The source-interval upper and lower maxima divided by 202 bound B. Old
sufficient radii must remain strictly below the lower necessary barrier.
The large remaining gap is retained, not described as closed conditioning.

## Proof boundaries

These witnesses are for an allowed common observed center. They do not say
that every noisy observation has a widely separated alternative. A known
capacity or independently fixed bath conductance would exclude the family;
this study does not analyze that different prior-constrained domain. It does
not turn numerical refusal into impossibility without a checked witness.
Seven ideal readings still identify the positive chain uniquely, while the
old tiny positive radii remain sufficient. No contradiction arises.

All 1328 source cards and 9296 reading intervals are reused mathematical
cases. Alternative parameters are derived models, not new specimens or
independent observations. The auditor constructs C and L independently of
the primary kernel and checks every center, scale, parameter and barrier.
It shares Fraction arithmetic, source admission, records and written algebra.
The old signed forward containments are reopened, not resynthesized. No
formal proof assistant, independent arithmetic library, human review,
calibrated sensor requirement, flight qualification or hardware authority is
claimed. Old negative findings and physical measurement gaps remain.
