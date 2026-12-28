# Two cooling conditions and an unknown nonloading readout

The [single-condition sensor study](../sensor-lag-identifiability-v1/reference.md)
retains multiple thermal/sensor triples even when its full ideal transfer is
known. Here the same physical parameter set is held fixed across two constant
known cooling conditions. Both capacities are unknown; no 60/40 constraint is
passed to the inverse. This is a conditional algebraic measurement-design
study, not physical calibration or full simulator equivalence.

## Transfer from the state equations

For core/surface rises c,v and readout z, assume

```
Cc*c' = q-g*(c-v)
Cs*v' = g*(c-v)-h*v
tau*z' = v-z.
```

Cc,Cs,g,tau,h are positive. Heat q is known and prescribed, initial rises are
zero, the readout has unit gain and extracts no heat. Ambient, capacities,
internal conductance and sensor dynamics remain identical in both conditions.
Define C=Cc+Cs, k=Cc/g and A=Cc*Cs/g. Eliminating the states gives

```
H_h(s) = z(s)/q(s) = 1/P_h(s)
P_h(s) = (1+tau*s)*(A*s^2+(C+h*k)*s+h)
       = h+(C+h*k+tau*h)*s+(A+tau*(C+h*k))*s^2+tau*A*s^3.
```

The physical normalization P_h(0)=h matters. An arbitrary monic denominator
without the correct input/output gain is not the supplied measurement object.
Known h may come from independent characterization or equivalently calibrated
DC information under this unit-gain model; an airflow-command label alone
does not establish its value. No finite sampled trace is assumed to identify
the complete exact transfer without error.

## Conditional unique inverse without a capacity split

For h1!=h2 construct

```
Q(s) = (P_h2(s)-P_h1(s))/(h2-h1) = (1+tau*s)*(1+k*s)
R(s) = (P_h1(s)-h1*Q(s))/s       = (1+tau*s)*(C+A*s).
```

The non-probe factors cannot coincide:
A-C*k = -Cc^2/g < 0, so A/C<k. Thus Q,R have exactly the shared normalized
linear factor 1+tau*s. This also covers tau=k, where Q has a repeated factor,
and tau=A/C, where R has one. They do not create a second common factor.

From that factor obtain tau, C=R(0), k=Q_linear-tau and A=P_cubic/tau.
Then Cs=A/k, Cc=C-Cs and g=Cc/k. Positivity and complete reconstruction of
both original polynomials are required, not only agreement of selected roots.
This establishes a unique inverse for the stated positive topology and ideal
paired transfers. It is not a claim that all sensor/thermal topologies or
arbitrary noisy datasets are identifiable.

An independent inverse avoids polynomial GCD. Writing Q=1+q1*s+q2*s² and
R=C+r1*s+P_cubic*s², use

```
B = r1-C*q1 = A-C*k = -Cc^2/g
tau = (P_cubic-C*q2)/B
k = q1-tau
A = r1-tau*C.
```

The denominator B is strictly negative in this model. The audit then recovers
both capacities and g and verifies every coefficient. Its forward transfer is
derived independently from det(M)/g, where

```
M(s) = [[Cc*s+g, -g,       0],
        [-g,     Cs*s+g+h, 0],
        [0,      -1,      tau*s+1]].
```

The readout/heat cofactor is g. The independent determinant uses the six
signed products of a 3x3 matrix, not the primary transfer formula.

## Exact identification is not practical calibration

When h1=h2, repeating the same transfer supplies no second intervention.
Those cases retain null recovered parameters. They do not inherit the authored
source parameters merely because the fixture generator knows them.

The difference quotient amplifies coefficient errors as the cooling conditions
approach each other. The recorded scalar (h1+h2)/abs(h2-h1) is 3 for a half/double
change and 201 for a 1% change. Additional subtraction indicators expose
cancellation in the tau formula. These are algebraic operation diagnostics,
not the condition number of the full inverse, uncertainty coverage or a
precision requirement for a real instrument.

The matrix also perturbs just the second transfer's cubic coefficient by
relative +/-1e-6 and +/-1e-3. A genuinely shared Cc,Cs,g,tau has identical
cubic coefficient tau*A in both conditions. Such independently perturbed
coefficients violate that exact constraint. Refusing them is correct for this
mathematical certificate; it does not show that a physical system with noisy
observations has no parameters. Approximate GCD or uncertainty-aware model
fitting is a different inverse problem and is not implemented or tuned here.

## Source and evidence boundaries

The authored source capacity 1800 J/K, cooling 28/5 W/K and conductances
6/12/24 W/K come from the [earlier thermal protocol](../surface-identifiability-v1/protocol.json).
The 10/100/1000 s levels are exposed candidate levels from the
[sensor protocol](../sensor-lag-identifiability-v1/protocol.json). Their new
combinations, four capacity splits, intervention ratios and perturbations
are sensitivities, not measured device specifications or an empirical holdout.
The new exact inverse receives no source capacity fraction.

Unknown heat/gain, initial state, sensor loading or additional sensor modes,
changed thermal parameters between tests, clock error, time-varying h and
electrothermal/motion feedback change the model. Physical observations and
independent validation remain absent. All original inverse ambiguities,
synthetic claim failures and source-export limits stay intact; no real sensor
calibration, aircraft qualification, hardware experiment or authority follows.
