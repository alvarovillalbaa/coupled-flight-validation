# First separating time under zero net sensor heat

This successor keeps the 1,328 three-node thermal cards, their 1.01% core-capacity
alternatives, the 1 mW signed port limit, and the two pointwise reading-error
budgets from the [preceding balance study](../balanced-sensor-heat-v1/README.md).
At the terminal reading, the signed integral of port power must be zero.

## Optimal terminal waveform

Write the unit step gap as q, its impulse gap as g = q′, the terminal time as T,
and the half-duration as h = T/2. A unit-peak waveform can maximize its linear
response to g by putting +1 on the largest h seconds of g in lag coordinates
and −1 elsewhere. To see the upper bound, subtract a median of g from the
kernel. This leaves the balanced integral unchanged. Taking the sign of the
centered kernel attains the bound and spends equal time at both signs.

The parent convolution gives q(t) = c t⁵ + O(t⁶) for c > 0. The two grounded
thermal generators are similar to symmetric matrices of dimension three.
Consequently q″ is a sum of at most six decaying real exponentials. A nonzero
sum of n distinct exponentials has at most n−1 zeros counted with multiplicity.
Divide out one exponential, differentiate and use Rolle's theorem to prove
this by induction. [Exponential quadrature and zero counting](https://www.colorado.edu/amath/sites/default/files/attached-files/bey-mon-2002.pdf)

The triple zero of q″ at zero leaves at most two zeros on positive lags.
The leading term makes q″ positive near zero. There is a negative value
between the positive and negative lobes of g. The leading nonzero exponential
in q has a positive coefficient because q is eventually positive, so q″ is
eventually positive. These two sign changes exhaust the remaining zeros. Thus g
has one positive lobe with one maximum and one negative lobe with one minimum.

When g(h) > 0, at least half the lags lie in the positive lobe and its largest
h seconds form one interval. When g(h) < 0, the smallest h seconds of the
negative lobe form one interval. For either sign s = sign(g(h)) the optimum is

    max over 0 ≤ a ≤ h of s × [2(q(a+h) − q(a)) − q(T)].

The holds at lags inside [a,a+h] have sign s, and those outside have sign −s.
Across the selected lobe the derivative of this expression can cross only
from positive to negative. When both endpoints of the interval are on the
same side of the lobe extremum, monotonicity gives the derivative sign. While
the ends straddle the extremum, the two endpoint values move in opposite
directions. Any window crossing the zero of g also has a fixed derivative
sign because the endpoint signs differ. At a = 0 the oriented derivative is
positive. The maximizing cut therefore lies at a = h or in a bracket with
opposite oriented derivative signs. If the direction cannot be certified, use
the unrestricted upper gain and a feasible balanced witness.

## Directed certificate

Use the inherited outward step and impulse intervals for the peak or the
bracket endpoints. Every spectral estimate serves only to propose a search
location. A loose estimate can slow the search or leave a time ambiguous.

The sensor diagonal of each symmetric propagator is a positive mixture of
exp(−λt) with weights summing to one. The magnitude of its slope is bounded
by its magnitude at zero and by 1/t since λ exp(−λt) ≤ 1/t. For the impulse
gap, the separate slopes have the same sign and the same sensor capacity Cₘ.
Thus |g′(t)| is bounded by min(G/Cₘ², 1/(Cₘt)) with conductance G and the first
term alone at zero. On an interior bracket this gives a uniform bound M on the
magnitude of the objective's second derivative. Its maximum cannot exceed the
larger directed endpoint value plus M times the squared bracket width divided
by eight. The larger endpoint also supplies a feasible waveform.

An upper gain at or below 2ε/P rules out separation for every balanced waveform
at that horizon, and a strictly greater attained gain certifies separation.
Adding a zero-power prefix preserves a feasible readout and exact heat
balance, so the optimum is nondecreasing with horizon. A lower failure time
and a later success time enclose the first separating horizon. The independent
audit uses the signed Taylor solver and reconstructs the chronological heat
ledger. The balance constraint applies only at the terminal reading. These
pairwise model bounds leave physical calibration, actuator energy, and joint
parameter recovery open.
