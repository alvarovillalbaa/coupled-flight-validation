# Seven finite readings in a known positive thermal chain

This is a mathematical successor to finite-sensor-heat-v1, not an instrument
qualification or a new set of observations. One question: can a single known
sensor-heat step identify all six constant positive parameters from seven
uniform readings, and what survives finite arithmetic and authored error boxes?
Old source parameters and results have already been exposed. The new blind
inverse receives only seven sensor intervals, actual heat, spacing and an error
budget. Source parameters enter forward synthesis and subsequent membership
checks, never inversion or root placement. Development uses authored controls;
the complete old matrix runs only after a local freeze, not external registration.

## Physical assumptions and units

With core/surface/sensor rises c,s,m and zero physical initial rises:

    Cc c' = -k(c-s)
    Cs s' = k(c-s)-h s-g(s-m)
    Cm m' = q+g(s-m).

Capacities are J/K, conductances W/K, time seconds, actual input q W and
readout K. Topology, placement, readout/time gains, unchanged cooling and
constant coefficients are known assumptions. There is no simultaneous core
input. An unknown constant additive readout offset is allowed. Unknown actual
heat/gain, physical initial state, ambient drift, extra modes, finite heater
bandwidth and changed installation are outside this theorem. The previous
unmetered common-scale family remains a counterexample to absolute calibration.

## Global ideal finite-sample theorem

For every six-tuple of strictly positive parameters and every spacing Delta>0,
seven exact noiseless readings at j Delta, j=0,...,6, determine that tuple
uniquely within this topology when actual q>0 is known.

Let C=diag(Cc,Cs,Cm). The stiffness energy is
k(c-s)^2+g(s-m)^2+h s^2, strictly positive away from zero. Thus
C^(-1/2) K C^(-1/2) is positive definite symmetric irreducible tridiagonal.
Its eigenvalues lambda_i are positive and distinct. Simplicity follows from
the three-term eigenvector recurrence: an endpoint component fixes the entire
eigenvector, so an eigenspace has dimension at most one. A zero sensor endpoint
component would force both remaining components zero. Collocated input/output
therefore gives the driving-point transfer

    Hm(s)=sum_i r_i/(s+lambda_i), r_i>0.

In particular the residue is the square of the normalized sensor component
divided by Cm. The seven step readings have the form

    Y_j=offset+q sum_i (r_i/lambda_i)(1-z_i^j),
    z_i=exp(-lambda_i Delta), 0<z_i<1 distinct.

Six increments m_j=Y_(j+1)-Y_j, j=0,...,5, obey

    m_j=sum_i w_i z_i^j,
    w_i=q r_i(1-z_i)/lambda_i>0.

H=[m_(i+j)]_(i,j=0..2)=V diag(w_i) V^T is positive definite,
with det(H)=product(w_i) product_(i<j)(z_j-z_i)^2>0. Solve

    H [c0,c1,c2]^T = -[m3,m4,m5]^T.

The monic polynomial z^3+c2 z^2+c1 z+c0 has exactly the three atoms as roots:
each row of the equation is the weighted sum of this polynomial at the atoms,
and the invertible Vandermonde matrix forces each value to zero. Order roots,
recover weights from m0,m1,m2, then lambda_i=-ln(z_i)/Delta and
r_i=w_i lambda_i/[q(1-z_i)]. This supplies Hm=B/D with
D=product(s+lambda_i) and B=sum_i r_i product_(j!=i)(s+lambda_j).
No derivatives, infinite-time readings or source eigenvalues replace the seven
finite readings. No claim of minimality among every conceivable readout design
is made. Three known modes are essential to this argument.

This is the elementary univariate Prony construction. Context was checked in
the public abstract of [Potts and Tasche (2013)](https://www.sciencedirect.com/science/article/pii/S0024379512007665)
(publisher full page returned403; no full-text claim), and the primary abstract
of [Kunis et al. (2015)](https://arxiv.org/abs/1506.00450). The proof and thermal
inverse here are explicit local derivations, not borrowed physical validation.

## One collocated transfer is enough

Use ascending B=[b0,b1,b2],D=[d0,d1,d2,d3], with any common positive scale.
The physical driving-point continued fraction is

    1/Hm=Cm s+g-g^2/[Cs s+g+h+k-k^2/(Cc s+k)].

Successive polynomial divisions recover the unique parameters:

    Cm=d3/b2
    g=(d2-Cm b1)/b2
    R10=d0-g b0
    R11=d1-Cm b0-g b1
    Cs=-g^2 b2/R11
    L=(-g^2 b1-Cs R10)/R11 = g+h+k
    R20=-g^2 b0-L R10
    k=-R20/R10
    Cc=k R11/R10
    h=L-g-k.

For a positive physical network R10,R11<0 and R20>0; the divisions do not
vanish. This inverse is invariant to common B,D scaling. It does not use an
absolute core-input normalization. Consequently a single calibrated collocated
sensor transfer suffices globally; the previous two-transfer result is still
correct as a sufficient experiment, but is not a minimality theorem.

## Conditional interval algorithm and independent checks

The protocol fixes1mW,Delta=1s and error half-widths0,1e-7,1e-4K before the
complete matrix. Each observed sample box is widened independently by B.
Outward320bit dyadic arithmetic propagates a Hankel determinant and Cramer
coefficient intervals. Derivative critical points of the midpoint cubic merely
choose test points. Robust interval signs at four points in[0,1], followed by
alternating-sign brackets of width<=2^-112, certify exactly three real interior
roots for every allowed coefficient vector. Weights must be strictly positive.
Range-reduced atanh series with160terms and a geometric tail encloses logarithms.
The interval spectral transfer and continued fraction enclose every matching
positive physical tuple. CERTIFIED_CONDITIONAL_ENCLOSURE does not assert a fit
exists for every independent noisy vector, nor noisy point uniqueness.

Any failed determinant/sign/weight/divisor/positivity check remains an explicit
NUMERICALLY_UNRESOLVED result. Failure of this particular algorithm is not
nonidentifiability. Conversely two distinct positive old networks with overlapping
seven-reading error boxes give a constructive nonunique-fit witness. Pair roles
are retained even where the inverse refuses. Identity controls are analytic zero.

Primary synthesis reuses the pinned older positive-uniformization exponential
at384bits/Taylor64 once per parameter tuple. Seven sensor readings follow a
new affine recurrence. The auditor independently builds A from capacities and
the stiffness matrix, uses signed Taylor80 with a matrix-norm tail at448bits,
and computes s-exp(A j Delta)s using powers of one exponential. It checks all
sample boxes, exact cofactor transfers, common-scale inversion, robust root
signs, weight extraction, spectral transfer and parameter membership. Independent
scalar exponential bounds check logarithmic rate certificates. Shared Fraction,
interval primitives, written algebra and source cards are disclosed; no separate
arithmetic library, formal proof assistant or human review is claimed.

## Initialization counterexample and limits

Take two different networks with the same g,h but different capacities/k.
Initialize each at its own post-step steady state
(q/h,q/h,q(1/h+1/g)). Every sensor reading is the same constant despite different
parameters; the increment Hankel matrix has rank zero. An unknown constant
readout offset cancels only when the physical initial-state assumption holds.

Global exact uniqueness supplies no uniform conditioning over all positive
parameters: residues can tend to zero, rates can coalesce, or sampled exponentials
can approach0/1, making the Hankel determinant arbitrarily small. Numerical
precision is computational and is not a sensor specification. The fixed timing
is authored rather than optimized. All1328 parameter cards,1152 setting views
and1944 old roles are reused mathematical cases, not new independent evidence.
No native admission, flight/electrothermal-motion equivalence, physical parameter
identification, hardware action, publication or recovered-laptop merge follows.
