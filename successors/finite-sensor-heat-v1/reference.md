# Finite readings of a prescribed sensor-heat step

The [parent derivation](../dual-heating-v1/reference.md) owns the positive
three-node topology and complete-transfer inverse. Reuse all authored source
parameters and old witness roles in place. No measured response,material
parameter,external body or hardware procedure is introduced.

With zero initial rises,core input0 and prescribed sensor heat q>=0,write
x'=A*x+b*q with b=(0,0,1/Cm). Capacities and all k,g,h are positive. A is
Metzler and its row sums are0,−h/Cs,0. The exact unit-step steady state is
s=(1/h,1/h,1/h+1/g),and x(t)=s−exp(A*t)*s. The conductance matrix is positive
definite because its quadratic form is k(Tc−Ts)^2+g(Ts−Tm)^2+h*Ts^2. Thus
the network is stable. Positivity gives x(t)=integral_0^t exp(A*u)b du>=0,
monotone step response and x(t)<=s. These are model identities,not thermal
metrology or a statement about installed hardware.

## Positive primary enclosure

Let lambda=max(−Aii),B=I+A/lambda. B is nonnegative with row sums<=1.
For u=lambda*t/2^k<=1/8,

```text
exp(A*t/2^k)=exp(-u)*sum_n>=0 (u^n/n!)*B^n.
```

Keep terms0..20. The omitted part is nonnegative and each entry is at most
u^21/21!/(1−u/22),since successive positive terms have ratio at most u/22
and exp(−u)<=1. Bound the scalar exponential between its odd21/even20
rational Taylor polynomials. Convert every matrix entry outward to96bit
dyadics and square k times with nonnegative interval products. Exact
substochasticity permits entrywise clipping to[0,1]. Propagating s then
encloses x. Add a declared1e−12K/W computational padding and clip to[0,s].
At t=0 all entries are exactly0. Wider-than3e−12K/W temperature intervals
remain explicit numerical diagnostics. Padding and widths are not sensor
uncertainty or a physical error budget.

## Separate signed-matrix audit

Independently assemble A from a conductance matrix and capacity diagonal.
Scale until r=||A*t/2^k||infinity<=1/16. A signed Taylor polynomial through
degree24 has matrix-norm remainder at most r^25/25!/(1−r/26),which bounds
every entry. This uses a signed matrix series,not the primary positive
uniformization or scalar exponential. Quantize to112bit center/radius balls.

For centers M and radii R,the squared ball has exact unrounded center M*M
and radius bounded entrywise by |M|R+R|M|+RR. Add the directed dyadic rounding
allowance at every square. Propagate s and use the same proved positivity
bounds. Every resulting independent temperature box must lie within its
stored padded primary box. Only pure parameter/time results are cached;the
full response/pair/decision schema and containment are checked each invocation.
Fraction,serialization,source objects and written network remain shared;this
is not a separate arithmetic library or a formal proof assistant.

Fresh state/cofactor polynomial determinants also reconstruct source and
candidate P,N. Thus every old core-input alias retains P while the added
sensor channel is evaluated under the same absolute heat/time assumptions.
No state/total-capacity source information is passed off as an observed value.

## Point-error boxes and complete roles

At each fixed time,subtract source/candidate sensor-temperature intervals and
enclose absolute difference. Identical parameter tuples have exact zero
difference despite separate numerical intervals;all zero-state initial readings
also coincide. The DCdifference is exact rational from s,as a nonfinite limit.

For a chosen finite vector define delta=max_j |q*(Tm_c−Tm_s)|. Independent
per-reading error boxes of half-width B overlap iff delta<=2B. Use the
computed outer delta interval:lower>2B certifies disjointness,upper<=2B
certifies overlap,and otherwise retain UNRESOLVED_ARITHMETIC. In particular,
numerical overlap at B=0 is not an exact-data alias. Overlap asserts a common
vector in independent component boxes,without physical noise correlation or
coverage. Combining all three positive-time readings retains every single-time
disjoint certificate. No continuous maximum or optimal timing is claimed.

All1944 old witness roles,including720 source-network replays,remain in
separate strata. The1224 nontrivial roles all have different DCresponses in
this particular exposed cohort;that fact is not a universal theorem. A
source-free k=g,Cc!=Cm endpoint-swap control has equal DC but distinct sensor
transients. It checks the limitation without being inserted into the source
matrix or labelled a new physical observation.

Finite pair discrimination within these witnesses is weaker than a global
finite-sample inverse over all positive networks. Times,0.001/0.01W inputs
and0/0.0001/0.001K boxes are authored sensitivities. Actual delivered heat,
input location,readout/clock gain,initial state,cooling and missing modes require
independent support before parameter identification. All old unknown-heat-gain,
finite-ramp,native negative and indeterminate evidence remains unchanged.
