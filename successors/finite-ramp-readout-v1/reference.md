# Finite cooling rise and a finite temperature-readout vector

The [parent](../cooling-switch-v1/reference.md) uses ideal derivative jumps.
This successor changes the intervention to a linear rise and compares actual
finite-time temperature values in that same prescribed-heat model:

```
Cc Tc'=q-k(Tc-Ts)
Cs Ts'=k(Tc-Ts)-g(Ts-Tm)-h(t)Ts
Cm Tm'=g(Ts-Tm).
```

Each scenario starts at its own exact steady state for h0. Reverse is not a
return leg of forward. Normalize temperatures by q/h0 for positive heat, and
time by the candidate-set clock

```
tau=1/max_candidates{(2k+h0)/Cc,[2(k+g)+max(h0,h1)]/Cs,2g/Cm}.
```

The normalized affine network, augmented by a constant state1, then has
infinity norm<=1 for every cooling value between the endpoints. The clock
depends on all declared candidates and neither source identity nor future
readout. It is an authored mathematical design, not an independently measured
response time. The ramp takes R*tau with R=1/4,1,2. Read at times
tau*[1/8,1/4,1/2,1,2]. These five times do not optimize an experiment or bound
a continuous-time separation maximum. No sensor clock error, electronic lag,+gain uncertainty or unmodeled cooling dynamics are included.

## A whole-step bound for the primary numerical calculation

On each local affine segment let `X'=(B0+B1*u)X` in augmented normalized
coordinates. The above clock gives `||B0||inf<=1` and `||B1||inf<=4` because
R>=1/4. Along any complex radial path of length1,the solution norm is at most
`M exp(1+4/2)=M exp(3)<21M`, where M bounds the initial augmented norm.
Polynomial coefficients make this segment's solution entire. Cauchy's
coefficient bound, following the [NIST DLMF integral formula](https://dlmf.nist.gov/1.9#iii),
then bounds every Taylor coefficient by21M on the unit circle. After degree32,
for d=1/8the whole-step remainder is at most

```
21M*d^33/(1-d) = 24M/8^33.
```

The primary computes the coefficient recurrence with directed Decimal60
arithmetic, adds that truncation bound at every step and propagates the full
state interval. All ramp ends lie on step boundaries, so no step spans a
coefficient-slope discontinuity. Stored pair differences round outward to
2^-60K. A1e-12Kwidth gate checks numerical precision only; it is not an
instrument specification or model-discrepancy allowance.

Exact affine-generator coefficient identities verify cancellation of internal
heat exchanges and the source/cooling terms. They are not an independently
integrated heat ledger or physical heat validation. The tail derivation is
shared written mathematics, not a proof-assistant certificate.

## Independent scalar calculation

Let x=Cc/k,y=Cm/g,u=x+y,v=xy,Ctot=Cc+Cs+Cm and
`A=Cs*u+x*Cm+y*Cc`. The parent's exact elimination gives

```
Cs*v*z''' +(A+h*v)z'' +(Ctot+h*u+h'*v)z' +(h+x*h')z=q.
```

With normalized time and readout, the right-hand side is h0. The audit forms
this scalar cubic independently from the rational parameters, retains all
h' terms during the ramp, and propagates z,z',z'' with Decimal100Taylor40at
half steps1/16. All three matching values are continuous at the ramp end.
It checks every stored pair-difference enclosure and reconstructs each finite
gap/noise decision without importing new state/numeric/study code. The network,
Taylor recurrence rule,source data and analytic alias proof are shared. This
is a separate higher-order calculation, not independent library verification,
physical observation or formal proof.

## Error boxes and controls

For the two five-sample readout vectors,let `Delta=max_i |z0_i-z1_i|`.
Equal independent absolute-error boxes of radius epsilon are disjoint iff
Delta>2epsilon. They overlap iff Delta<=2epsilon:the midpoint vector supplies
one common observation. With outer gap bounds,lower>2epsilon certifies
DISJOINT,upper<=2epsilon certifies OVERLAP,and crossing the threshold remains
UNRESOLVED_ARITHMETIC. These are full pointwise boxes;overlap does not prove
compatibility with a physically correlated error process. All error budgets
0/1e-8/1e-6/1e-4Kare authored sensitivities,not calibrated sensor accuracy.

Zero heat under the specified steady initialization gives an identically zero
trajectory. For the equal-time continuum,x=y and fixedCs,Cc+Cm preserve the
entire scalar equation for arbitrary known cooling and matched initial output.
The parent all-time proof is reused and these invariants are rechecked;aliases
are not inferred from numerical coincidence at five points. Repeated-cooling
cases retain one self-only view and make no pair-discrimination claim.

All576cases,2304parent slots,6912ramp slots and27648error views remain. Only
the1944positive-heat unequal-time pairs require numerical trajectories. No
source parameter,derivative or hidden state is used to select a candidate;
this study assesses pair-vector separation rather than implementing a selector.

[NIST SP250-91 section1.4.1](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.250-91.pdf)
discusses installation-dependent composite thermometer response. That passage
was inspected as methodological context only;no cryogenic response number or
calibration parameter is transferred. Actual actuator response,settling,gain,
sampling uncertainty,noise and omitted dynamics still need independent evidence.
No native electrothermal/motion model,physical identification,hardware or
operating authority is admitted by these conditional synthetic calculations.
