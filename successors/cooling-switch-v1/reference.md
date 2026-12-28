# Cooling variation, operator order and thermal readout ambiguity

The [parent](../sensor-loading-v1/reference.md) derives two endpoint-reversed
models, or an open equal-time continuum, with identical transfer for every
constant cooling h. That theorem concerns a time-invariant experiment. Here
we change the intervention while preserving the three-state network:

```
Cc Tc' = q-k(Tc-Ts)
Cs Ts' = k(Tc-Ts)-g(Ts-Tm)-h(t)Ts
Cm Tm' = g(Ts-Tm).
```

Temperatures are ambient-subtracted rises, and q is known prescribed heat.
All capacities and couplings are positive constants. h(t)>0 is independently
known, the sensor gain is one, and no lead loss, electronic lag, self-heating,
temperature-dependent coefficients or native electrothermal/motion feedback
is included. Units follow the parent authored SI card. No measured parameter
or actual heater/cooling command is supplied.

[NIST SP250-91, section 1.4.1](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.250-91.pdf)
motivates treating installed thermometer dynamics separately from a nominal
response time. Its installation dependence and composite response discussion
provide methodological context only; no cryogenic coefficient, response value
or calibration formula is imported. The switched-network argument below is
derived for our own declared topology, not attributed to NIST.

## Eliminate states without commuting cooling and differentiation

Write x=Cc/k,y=Cm/g, u=x+y,v=xy, Ctot=Cc+Cs+Cm and
A=Cs*u+x*Cm+y*Cc. Let z=Tm and D=d/dt. Then Ts=(1+yD)z and
`(1+xD)Tc=Ts+q/k`. Summing the three energy equations and applying (1+xD)
cancels the derivative of prescribed q. The cooling part is

```
(1+xD) h(t) (1+yD) z
 = h z + h(x+y)z' + hxy z'' + x h' z + xy h' z'.
```

Thus the exact scalar output equation is

```
Cs*v*z''' + (A+h*v)*z''
 + (Ctot+h*u+h'*v)*z' + (h+x*h')*z = q.
```

Directly substituting h(t) into the constant-h transfer polynomial would omit
the h' terms. Endpoint reversal preserves Ctot,A,Cs,u,v but exchanges x and y.
Its only asymmetric coefficient is therefore x*h'*z. Two reversed candidates
cannot share the same prescribed-input output on an interval where
`(x-y)*h'*z` is nonzero. This is exact-model discrimination, not a finite-noise
identifiability guarantee or an assertion about an actual cooling actuator.

When x=y=t, the entire equation depends only on Cs,t and S=Cc+Cm. Every
0<c<S with Cc=c,Cm=S-c,k=c/t,g=(S-c)/t retains that same equation for arbitrary
known h(t),q(t). With common zero output derivatives through second order,
or the prescribed consistent steady initialization and matching conditions,
uniqueness of the scalar linear ODE preserves the same output. The open
continuum is not reduced to the three stored rational witness fractions.
Internal core temperatures and feedback laws depending on them can still differ.

## An ideal known cooling step

Let Delta_h=h_after-h_before, keep q finite and constant across the step,
and assume no impulse of energy. All three state temperatures are continuous.
z and z' are continuous, while the surface derivative changes by
`[Ts']=-Delta_h*Ts/Cs`. Since z'=(Ts-z)/y,

```
[z''] = -Delta_h*(z+y*z')/(Cs*y).
```

The same condition follows by integrating the scalar equation across the step,
with h' interpreted as its finite delta contribution. At a steady precondition,
z=q/h_before,z'=0. Positive q, nonzero Delta_h and unequal branch times give
distinct curvature jumps for the two candidates. Given Cs from the preceding
exact constant-cooling inverse, this selects which branch time belongs to the
sensor. That input is not taken from the generator's private Cs for an admitted
inverse. Repeated-cooling cases have no parent inverse and stay self-only
forward controls. With q=0 and the specified steady initial condition, every
state is zero, so changing h gives no output discrimination.

The selector accepts only Cs, candidate sensor branch times, before/after h,
z,z' and the curvature jump. It rejects extra fields. No source core state,
source label, parameter truth, independent-sensor-fact field or higher future
derivative enters selection. Matching the generated source is checked afterward.
This is a feature-isolated algebra experiment; its ideal curvature is not a
measured derivative and exact equality is not a noisy estimator.

## Complete derivative matrix and independent calculation

All 576 parent cases remain, including 144 repeated-cooling controls. Cross
two separately initialized directions and q=0,1 W to retain 2,304 slots. The
reverse direction is a separate steady-start scenario, not the return leg of
an executed trajectory. Twin cases keep both candidates, continuum cases keep
all three witnesses plus the analytic continuum certificate, and repeated
cases keep one self-only forward view. There are 4,464 candidate views.

The primary uses the post-switch three-state matrix A and constant input bq:
X^(1)=A X^(0)+bq and X^(n+1)=A X^(n) for n>=1. It retains output derivatives
of orders 0 through 6, not a finite-time Taylor approximation or trajectory.
Summed energy gives `Cc*Tc'+Cs*Ts'+Cm*Tm'=q-h*Ts` and its differentiated
identities. Internal exchanges cancel and no storage jump is introduced.

The audit independently forms constant-h scalar coefficients from six-product
state determinants at h=0,1, using the determinant's affine dependence on h.
It adds the derivative-of-h terms from the operator product. Starting with
z(0)=q/h_before,z'(0)=0 and the jump above, the scalar cubic recurrence rebuilds
derivatives 3 through 6. It also reconstructs

```
Ts = z+y*z'
Tc = Ts + [Cs*Ts'+h*Ts+Cm*z']/k
```

and checks four differentiated energy balances from the seven output jets.
This shares written physics and parent data but imports no primary network,
selector or study. Exact agreement checks implementations; it supplies no
independent physical observations or formal proof-assistant certificate.

For unequal-time positive-heat slots, half the absolute curvature separation
is reported as a mathematical equal-error separation radius in K/s². It is
not an assumed sensor uncertainty or evidence that such curvature can be
resolved experimentally. Finite cooling rise time, unknown initial state,
temperature noise, numerical differentiation, readout bandwidth, calibration
and physical model discrepancy remain open. No native simulation, material
limit, flight control or hardware authority is changed.
