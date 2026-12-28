# Actuation location changes what a temperature transfer can identify

Keep the positive capacities and conductances of the
[loaded-sensor parent](../sensor-loading-v1/reference.md). Add an independent
prescribed heat Qm at the sensor, alongside core heat Qc:

```text
Cc*Tc' = Qc-k*(Tc-Ts)
Cs*Ts' = k*(Tc-Ts)-h*Ts-g*(Ts-Tm)
Cm*Tm' = Qm+g*(Ts-Tm).
```

Rises are ambient-subtracted, initial rises zero, readout gain one, time units
calibrated, and both inputs represent actual heat delivered at their named
nodes. The network and constant cooling must be the same for both transfer
observations. These assumptions are mathematical, without metrology evidence.
The new sensor input is an added experimental capability. No hardware or heater
construction procedure is supplied.

## Complete transfers retain absolute gain

The capacitance/conductance matrix is unchanged:

```text
M(s) = [[Cc*s+k, -k,               0],
        [-k,     Cs*s+k+h+g,     -g],
        [0,      -g,          Cm*s+g]].
```

Cramer's rule gives Hc=Tm/Qc=kg/det(M)=1/P and Hm=Tm/Qm=N/P. The core-input
numerator is a nonzero constant, so it has no pole-zero cancellation hiding a
mode. P is the inherited cubic det(M)/(kg). The added sensor cofactor gives

```text
N0=1+h/g,
N1=[Cc*(k+h+g)+k*Cs]/(k*g),
N2=Cc*Cs/(k*g).
```

P and N use ascending powers of s. Hc has absolute units K/W; its normalization
fixes P0=h. Merely knowing poles or arbitrarily monic coefficients is not the
same data. N=Hm/Hc is a dimensionless polynomial in s, with coefficient units
1,s,s². Pj has units (W/K)*s^j. No measured transfer is claimed here.

## A global positive-model inverse at one setting

For a positive network, the data determine

```text
h=P0,
g=h/(N0-1),
Cm=P3/N2,
x=(Cm*N0+g*N1-P1)/g = Cc/k,
Cs=g*N2/x,
Cc=g*N1-Cs-x*(h+g),
k=Cc/x.
```

Every denominator is positive for a positive source network. Require
P2=Cm*N1+g*N2, positive reconstructed parameters and complete P,N reconstruction.
These are also sufficient for the reconstructed network to realize those
coefficients. Every possible positive real network must satisfy the same
formulas, so the solution is globally unique within this topology. No square
root or branch choice remains. The exact implementation uses rational data;
an incompatibility with the exact model is not a physical-model refusal or a
noise-tolerant calibration result.

The independent auditor derives each transfer from six-product state/cofactor
determinants. It then uses polynomial long division instead of the primary
DC/leading-coefficient elimination. Direct expansion gives

```text
P(s)-(Cm*s+g)*N(s) = -g-g*x*s.
```

The quotient is g+Cm*s and the remainder is −g−g*x*s, recovering g,Cm,x. The
remaining coefficients recover Cs,Cc,k and h, and fresh determinants reconstruct
all observations. The source generator, total capacity and known cooling are
absent from both inverse inputs. Source membership is checked afterward.

## What happens to the old aliases

The older core-only transfer can have endpoint-reversed twins or an open
continuum. Every retained witness keeps its original Hc. A different positive
network cannot also keep the full N, by the inverse theorem above. At a
repeated-root family, Cc=c, Cm=S−c, k=c/t and g=(S−c)/t on 0<c<S. Then
N0=1+h*t/(S−c), whose derivative h*t/(S−c)² is strictly positive. This proves
discrimination of the whole continuum, not just three numerical witnesses.
DC alone is not universally enough for unequal-root twins: if k=g but Cc≠Cm,
the twin keeps N0 while N2 changes. A source-free control retains that limit.

The 576 old case labels and both setting roles remain. Repeated settings and
reused physical networks remain duplicate mathematical views, without new
independent evidence. No old ambiguity or finite-ramp error-box result is erased.

## Unknown heat gain leaves an absolute scale unresolved

Now let both nominal commands deliver actual heat eta times the command, with
unknown common eta>0 and no independently supplied absolute cooling or other
thermal reference. For any alpha>0, multiply all capacities, k,g,h and eta by
alpha. The temperature state matrix is unchanged (conductance/capacity ratios),
as is the command-input matrix (eta/capacity). Thus the complete temperature
trajectories coincide for every command history and identical initial state.

Equivalently P scales by alpha and N is unchanged. The command transfers
eta/P and eta*N/P therefore stay identical. Stored energy, heat delivered and
heat rejected all scale by alpha; conservation remains valid at every scale.
Temperature and nominal commands alone do not determine an absolute energy
scale. An independently known h or another absolute thermal reference would
exclude this family; the claim is not made under such a fact.

The study retains two fixed alpha controls per setting; the written invariance
covers all alpha>0. These controls are not physical uncertainty intervals.
Separate calibration of heat delivery/node placement, output gain, time,
initialization and unchanged thermal properties remains essential before
interpreting an experiment.

No finite-duration or finite-bandwidth experiment, noise-aware estimator,
instrument specification, nonlinear feedback or full electrothermal/motion
equivalence follows. The written network, source cases and Fraction library
are shared. Independent determinant/division checks are not a formal proof
checker or physical validation. No measurement, hardware, publication or
operating authority is supplied.
