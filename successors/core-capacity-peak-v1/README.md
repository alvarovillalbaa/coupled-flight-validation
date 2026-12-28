# Critical power and duration for a change in core heat capacity

Keep the 1,328 model cards and the same 1.01% core-capacity
alternatives. The goal is to resolve pairs left open by the old
all-horizon gain bounds and find the first separating horizon when
the peak power is 1 mW. The experiment allows signed sensor heat at
that peak, finite adaptive readings and a deterministic error bound.
[Parent model and convolution proof](../long-horizon-thermal-v1/README.md)

## From the observed step to the best signed input

Let q(t) be the difference in sensor temperature under a unit step on
the original and alternative models. The parent derived q as a positive
multiple of the convolution of six exponential densities. It is
positive for t > 0, analytic, and log-concave. With q(0) = 0 and decay to
zero, it increases to a unique maximum M and then decreases.
[Prékopa's convolution result](https://acta.bibl.u-szeged.hu/14411/)

The impulse difference is q′. A signed power limit P allows separation
P times the integral of |q′| up to the reading time by matching its
sign in reverse lag. If a read occurs at time T, the optimal
separation per unit of peak power is

    J(T) = 2 max{q(t) for 0 ≤ t ≤ T} − q(T).

This increases to 2M. For a measurement error bound ε, a pair
can separate at a finite horizon exactly when P exceeds ε/M.
At equality, every finite horizon still permits a common reading.
Below the first separating horizon, midpoint observations also
keep an adaptive experiment on the same branch in both models.
[Midpoint argument](../excitation-obstruction-v1/reference.md)

## Directed bounds

Two strictly opposite signs of q′ bracket the mode in [a,b].
At a, the slope of log q is q′(a)/q(a). A concave function is at
most its tangent, so throughout the bracket

    q(t) ≤ q(a) exp((b − a) q′(a)/q(a)).

The implementation uses outward intervals for q and q′. For the
nonnegative upper exponent z < 1 it uses exp(z) ≤ 1/(1−z),
which follows term by term from the power series. The lower
bound on M is the larger of the two directed q lower endpoints.
Reciprocals give a directed critical power interval.

Before a, the upper bound on J is the upper bound on q(T).
After a, 2 times the upper bound on M minus the lower bound on
q(T) is valid. For attainable lower bounds, the constant-power
step yields q(T). If a chosen switch lag ℓ belongs to [0,T],
an input that holds −P up to T−ℓ and +P thereafter gives
separation per unit P equal to 2q(ℓ)−q(T). This is an explicit
model waveform even when the precise mode is unknown. Each
certified lower time still admits a common reading with any
input, and each certified upper time has an explicit separating
input. The search keeps inconclusive intervals when strict
inequalities cannot be established.

The primary uses the positive matrix uniformization from the
preceding study. The audit uses the independent signed Taylor
solution for the entire step state. It derives q′ separately from
the sensor balance using the surface and sensor responses. The
proof concerns these named alternatives and the single measured
port. Physical calibration and joint six-parameter recovery
remain open.

Replay `run.py replay --freeze-sha256 HASH` using the externally
bound freeze digest in the
[verification receipt](../../docs/results/2026/11-25/core-capacity-peak-verification.json).
