# Common thermal readout under polynomial bias

The preceding study selected heating profiles and times for individual model
pairs. This successor asks what a fixed catalogue can guarantee across those
pairs. It keeps the same 1.01% core heat-capacity perturbation, known remaining
parameters, sensor prediction, signed net-zero heat, error bound and source cards.

The first block applies +1 mW for half its duration and −1 mW for the other
half. Successive blocks reverse that sign. Register block durations of 300,
600, 1200, 2400, 4800 and 9600 s, and inter-block waits of either zero or one
block length. Read at every block end. A degree-`d` run uses `d+2` blocks.
Include only runs through 38,400 s. Sweep degree two and three independently.
Allow separately reset equilibrium runs, each with its own arbitrary degree
`d` bias and unknown errors bounded independently at each read.

An equally spaced finite difference cancels the nuisance polynomial. Its
weights have L1 norm two. For true contrast gap magnitude `g`, a pair separates
strictly at error halfwidth `e` iff `g > 4e`. The rank-`d+1` polynomial space
is the full kernel of this contrast. Overlapping contrast intervals therefore
imply overlapping complete read vectors under the protocol, including at
equality. With independent resets and biases, a set of schedules separates a
pair iff at least one of its schedules separates the pair.

Compute directed intervals for `g/4` on all 775 pairs with separating
predecessor witnesses. At the inherited ±100 nK error, also retain the
all-duration obstructions on the remaining pairs. Retain the ±100 µK control
over all cards. The lower-error precision calculation is restricted to the 775
previously separable pairs. Enumerate every schedule and distinct two-schedule
combination. Report maximum coverage at ±100 nK and the largest uniform
critical halfwidth, optimizing them independently. For a schedule set the
uniform critical halfwidth is the minimum over pairs of the maximum across its
schedule radii. Report the full catalogue as a comparator. Resolve equal lower
scores by summed run time and then registered index. Report both the best
certified lower score and the highest possible score from the interval uppers.
Finite separation requires an error strictly below the critical halfwidth.

Capture the first frozen result, replay it byte for byte and independently
integrate the full chronological temperature histories. The auditor derives its
weights from the read clocks and enumerates subset scores via a separate
calculation. This is a fixed catalogue comparison in the synthetic model under
exact timing, equilibrium repeats and ideal signed-power control. It does not
establish achievable hardware noise, undocumented drift rejection, optimal
control outside the catalogue, or identifiability with free nuisance parameters.
