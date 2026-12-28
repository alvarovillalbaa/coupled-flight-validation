# Excitation-independent obstruction for the thermal inverse

Keep the positive three-node chain and same one-coordinate alternatives
as the [accepted single-parameter study](../local-thermal-obstruction-v1/reference.md).
The capacities are $C_c,C_s,C_m$ in J/K and the conductances
$k,g,h$ are in W/K. Heat $u$ is known and enters only the sensor.
The initial temperature rises vanish. The observation is the sensor
rise $m$ with a deterministic error of absolute value at most
$\epsilon$ at each reading.

## From propagation to impulse separation

Let $P(t)=\exp(At)$ for the homogeneous temperature matrix. Its
off-diagonal entries are nonnegative and its row sums are nonpositive.
Choose a sufficiently large $\lambda$ so $I+A/\lambda$ is
entrywise nonnegative with row sums at most one. The exponential
is a Poisson-weighted sum of its powers. Thus every entry lies in
$[0,1]$, also for each modified matrix. This is the substochastic
version of the uniformization expansion. [Hobolth and Jensen](https://doi.org/10.1239/jap/1324046009)

Apply the forward and backward equations for $P$ to its sensor
column and row. They give

$$
 P_{sm}(v)\le (g/C_s)v,\quad
 P_{ms}(v)\le (g/C_m)v,\quad
 P_{mc}(v)\le (g/C_m)(k/C_s)v^2/2 .
$$

For example, $(P_{ms}+P_{mc})'\le g/C_m$. Then
$P_{mc}'=(k/C_s)P_{ms}-(k/C_c)P_{mc}$ gives the two-edge
bound. The core response to a sensor impulse is an exponential
average of its past surface response, so $P_{cm}$ and $P_{sm}$
both belong to $[0,(g/C_s)v]$. This bounds their **absolute**
difference even if their order reverses.

Put $a=10101/10000$. For $C_c\to a C_c$ only the core row
changes, by the diagonal/off-diagonal pair of magnitude
$(1-1/a)k/C_c$. For $h\to a h$ only the surface cooling
diagonal changes, by magnitude $(a-1)h/C_s$. Duhamel's
identity writes the impulse-response difference as the
modified propagator applied to that row difference and
the original sensor impulse column $P(v)e_m/C_m$.
The corresponding sensor return path has length two or one.
Integrate $v(t-v)^2$ or $v(t-v)$ to obtain

$$
 |\Delta G(t)|\le K_d t^d,\qquad
 K_4=\frac{(1-1/a)g^2k^2}{24 C_c C_s^2 C_m^2},\qquad
 K_3=\frac{(a-1)g^2h}{6 C_s^2 C_m^2}.
$$

Here $G$ maps heat impulse energy to sensor temperature.
The formula allows arbitrary signed bounded inputs. For the old
positive step of power $P_0$, integrating gives exactly the
old polynomial cap $K_dP_0t^{d+1}/(d+1)$ before adding the
old reading enclosures. The program checks all 18,592 such
source cap identities.

## Any peak and absolute energy budget

Suppose $|u|\le P$ and $\int_0^T |u|\,dt\le E$. For $P>0$,
write $w=\min(t,E/P)$. The envelope of sensor separation at
time $t\le T$ is

$$
 |\Delta m(t)|\le K_d P\frac{t^{d+1}-(t-w)^{d+1}}{d+1}.
$$

The weight $(t-s)^d$ is decreasing in the input time $s$.
For a fixed total absolute heat the weighted integral is greatest
when it is allocated to the earliest interval $[0,w]$ at the
power cap. To see this, subtract that early pulse from $|u|$,
and subtract the constant weight $(t-w)^d$ from the integrand.
The remaining product is nonpositive on each side of $w$, and
the subtracted constant term contributes nonpositively by the
total budget. This optimizes the polynomial envelope, which
bounds the true response. For zero peak or zero energy the bound
is zero. The bound is nondecreasing in $t$, so evaluate at $T$.

If the bound is at most $2\epsilon$, the midpoint of the two
actual temperatures is an admissible shared reading at every
sample time. This conclusion is simultaneous for all times
along any admissible input. It also defeats any finite adaptive
plan that only sees the sensor readings. Start with its common
initial input. At each chosen next sample, use the midpoint of
the two responses to the common preceding input. The controller
then has the same past inputs, times and reports on both
models, and chooses the same next input and sample time.
Induction constructs a common finite transcript. With a fixed
internal random seed the same argument applies to a guarantee
required on every realization.

The two parameter values differ by more than 1% relative to the
smaller value. Any interval containing both exceeds the target
diameter. The shared transcript therefore rules out a uniform
guarantee in that coordinate even when the other five are known.
The two alternatives can require different shared transcripts.
They are admissible positive alternatives to each source card,
not additional sampled configurations.

## Necessary thresholds and evidence boundary

With only a peak cap, the alias persists when
$P\le 2\epsilon(d+1)/(K_d T^{d+1})$. With only a total energy
cap, it persists when $E\le 2\epsilon/(K_d T^d)$, by the
pointwise maximum of the impulse envelope. At fixed peak the
corresponding time threshold solves exactly
$T^{d+1}=2\epsilon(d+1)/(P K_d)$. To avoid both specific
obstructions one must exceed the larger of their respective
thresholds. Equality still permits an alias. These are necessary
model bounds, with no assertion of recovery beyond them.

The separate audit rebuilds the path factors with beta integrals,
integrates the energy envelope independently using its binomial
polynomial and checks both signs of every duration bracket.
Duration brackets have width $1/1024$ s. The two fixed-error
comparisons, all source cards and the old positive step are
retained. Source outcomes and a scalar calculation of ranges
were available before the local freeze.

This is an experiment-independent obstruction in the stated
linear model. It concerns a single heat port and a single
temperature measurement under deterministic pointwise errors.
A different observation port, initial state, parameter model or
physical instrument needs its own analysis. The calculated
thresholds are not physical power settings or measured noise
requirements.
