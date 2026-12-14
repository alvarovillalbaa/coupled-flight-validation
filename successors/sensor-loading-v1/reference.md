# A thermal readout can store heat and change identifiability

The [paired-cooling predecessor](../paired-cooling-v1/reference.md) identifies
an unknown nonloading first-order readout under its stated topology. This
successor changes that topology explicitly. A sensor with positive heat capacity
Cm exchanges heat with the surface through g and measures its own temperature.
It adds storage rather than an electronic delay to a two-node plant.

[NIST SP250-91, section1.4.1](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.250-91.pdf)
discusses installed thermometer response using heat capacities and thermal
resistances, and warns about composite thermometer/block response. This is
methodological motivation only. Its cryogenic calibration parameters, response
times and empirical approximation are not imported into this model. The new
network and every added sensor value are authored assumptions.

## Transfer, energy and complete ambiguity

For ambient-subtracted rises and prescribed known heat q:

```
Cc*Tc' = q-k*(Tc-Ts)
Cs*Ts' = k*(Tc-Ts)-h*Ts-g*(Ts-Tm)
Cm*Tm' = g*(Ts-Tm).
```

All capacities and conductances are positive. Initial rises are zero, the
readout has calibrated unit gain, and h is independently known in both tests.
Summing gives stored-energy rate `Cc*Tc'+Cs*Ts'+Cm*Tm'=q-h*Ts`; both internal
exchanges cancel. No electronic lag, lead loss or sensor self-heating is added.

The state matrix in the Laplace domain is

```
M = [[Cc*s+k, -k,             0],
     [-k,      Cs*s+k+h+g,   -g],
     [0,       -g,           Cm*s+g]].
```

The heat-to-readout cofactor is k*g. Set x=Cc/k and y=Cm/g. Then Tm/q=1/P_h:

```
P_h(s) = h + [Cc+Cs+Cm+h*(x+y)]*s
           + [Cs*(x+y)+x*Cm+y*Cc+h*x*y]*s^2
           + Cs*x*y*s^3.
```

The constant h fixes physical normalization; an arbitrary monic denominator
without its gain is insufficient. With distinct known h1,h2, differences of
the linear and quadratic coefficients identify u=x+y and v=x*y. The unchanged
cubic coefficient identifies Cs=P3/v. Let S=P1(h1)-h1*u-Cs and
J=P2(h1)-h1*v-Cs*u. Thus S=Cc+Cm and J=x*Cm+y*Cc.

The positive roots of t²-u*t+v identify the unordered pair {x,y}. If x!=y,
each ordering gives exactly one solution of `[1,1;y,x]*[Cc,Cm]=[S,J]`, followed
by k=Cc/x,g=Cm/y. The two physical candidates are exactly endpoint reversals:
`(Cc,Cs,Cm,k,g)` and `(Cm,Cs,Cc,g,k)`. They preserve every coefficient for **all
constant h**, not only the two tests. Under the positive topology there are
no additional candidates. Two roots/candidates are never called unique because
the fixture generator happens to know which endpoint was named the sensor.

If x=y=t, consistency requires J=t*S. Every c in the open interval(0,S) gives
`Cc=c,Cm=S-c,k=c/t,g=(S-c)/t`, with the same complete all-h transfer and Cs.
This is a continuum certificate, not three discrete fits; three rational
witness fractions are retained as arithmetic controls. Repeating h1=h2 supplies
no second intervention and retains null inverse results.

The written result applies to positive real roots. The finite registered matrix
has rational branches. The exact implementation labels a non-square rational
discriminant UNRESOLVED_NONRATIONAL_ROOTS, without falsely excluding a valid
real-parameter model. It is not a general algebraic-number or noisy calibration
estimator. Cooling and branch separation amplification indicators describe
specific subtractions, without full condition numbers or physical error bounds.

## Which additional sensor facts help

An independently known **branch ratio Cm/g** labels y. It selects one unequal-root
candidate but leaves the repeated-root continuum. This is an exact model
coefficient, not the assembled sensor's observed63%response time or a vendor
time constant that can be transferred across installations.

Known Cm selects the unequal-root candidate unless Cc=Cm: then both capacities
are equal and swapping k,g remains invisible. In a repeated-root continuum,
known Cm fixes c=S-Cm and gives one candidate. Knowing both Cm and g fixes y
and the endpoint capacity, resolving both families under the exact assumptions.
These are independently supplied hypothetical facts, never measurements inferred
from the same transfer or proof of practical sensor calibration.

## Hidden core response and operating boundary

At steady heat, Ts=Tm=q/h and Tc=q*(1/h+1/k). Endpoint-reversed candidates can
therefore agree perfectly at the readout while disagreeing at the core. In the
repeated-root family, Tc/q=1/h+t/c ranges over `(1/h+t/S,infinity)` as0<c<S.
The lower endpoint is open and the ideal family has no upper bound. This does
not establish arbitrary real equipment temperatures; physical bounds on capacity,
coupling, material behavior and nonlinearity would constrain the family.

Core temperature drives resistance in the older coupled proxy. Equality of this
prescribed-heat/readout transfer consequently does not prove electrothermal,
motion, finite-initial-state or closed-loop equivalence. No source feedback
trajectory, old surrogate or operating limit is changed by this new topology.

Primary Fraction formulas are checked by an independent six-product determinant,
polynomial arithmetic, integer bisection and Cramer's-rule inverse. Each all-h
signature is independently reconstructed at h=0,1: the determinant is affine
in h because h appears in only one matrix entry. These are mathematical
cross-checks under shared equations, without independent observations or a
formal proof assistant. Physical sensing/loading, heat gain, cooling, metrology,
initial states and uncertainty-aware inference remain necessary.
