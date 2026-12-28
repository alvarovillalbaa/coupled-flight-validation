# Sensor response and thermal parameter ambiguity

The previous [surface study](../surface-identifiability-v1/reference.md) fixes a
60/40 core/surface capacity split. With total capacity `C`, conductance `g`, known
constant convection `h` and prescribed heat `q`, its zero-state transfer from
heat to true surface rise is `b/[h*(p^2+a*p+b)]`, where

`a = g/(alpha*(1-alpha)*C) + h/((1-alpha)*C)` and
`b = g*h/(alpha*(1-alpha)*C^2)`.

Here a new, nonloading readout state satisfies `tau*z'=surface-z`. Its output
transfer is `b/[h*tau*(p+1/tau)*(p^2+a*p+b)]`. This adds an observation model,
not another thermal store or a change to the original simulator.

Suppose the complete noise-free transfer is known and has three positive real
decay rates `lambda_1,lambda_2,lambda_3`, numerator their product divided by h.
Each sensor rate `1/tau` must be one of these poles: the numerator is a nonzero
constant, so no pole can cancel. For a sensor assignment, the other two rates
fix `a` as their sum and `b` as their product. The remaining inverse is

`b*C^2-a*h*C+h^2/(1-alpha)=0`,

`C = h*(a +/- sqrt(a^2-4*b/(1-alpha)))/(2*b)`,

`g = alpha*(1-alpha)*b*C^2/h`.

Negative discriminant excludes that assignment. A positive discriminant gives
two positive capacities: a,b,h are positive and the square root is less than a.
A zero discriminant gives one. With three distinct possible sensor poles there
are at most six positive parameter triples; this enumeration is complete for
the stated topology and known transfer. Repeated observed poles must retain
multiplicity while duplicate sensor assignments must not increase the number
of distinct physical parameter triples.

For example, the authored rates `(0.001,0.01,0.1)/s` leave a sufficiently large
ratio in every remaining pole pair to give a positive discriminant. The three
possible sensor time constants are 1000,100 and10 seconds. These are authored
test values, not plausible bounds or measurements of a particular sensor.
Independently knowing tau selects its pole assignment, but generally leaves the
original twofold thermal ambiguity. Fitting more heat probes cannot resolve
equal transfer functions under zero initial state. A physical identification
campaign needs independently characterized sensing and additional informative
channels/conditions, with uncertainty and loading evaluated separately.

Primary numerical checks integrate all three states and a heat rejection
ledger. The independent audit instead computes the observed step response from
the known poles. For distinct rates it is
`S(t)=(1-sum(a_i*exp(-lambda_i*t)))/h`, with
`a_i=product(lambda_j/(lambda_j-lambda_i),j!=i)`.
For a repeated rate lambda and a different rate nu, the transient becomes
`(A+B*t)*exp(-lambda*t)+D*exp(-nu*t)`, where
`D=lambda^2/(lambda-nu)^2`, `A=1-D`, `B=lambda*A+nu*D`.
Its analytic time integral gives the ramp response; pulse and held-ramp probes
follow by superposition. An independent two-pole formula gives true surface,
and `core=(1+h/g)*surface+(1-alpha)*C*surface'/g` reconstructs the core. Integrating
surface gives rejected heat; no primary numerical recurrence is shared.

Sensor first-order response is contextual rather than a calibrated assertion:
[Augustin and Fröhlich (2019)](https://pmc.ncbi.nlm.nih.gov/articles/PMC6566318/)
describe such an approximation and show that construction,installation,medium
and temperature affect real response. No parameters or observations from that
paper enter this experiment. The new lag is constant and nonloading by
assumption; a real contact sensor can alter the system it measures.
