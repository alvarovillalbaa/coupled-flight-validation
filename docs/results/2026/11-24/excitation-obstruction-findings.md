# AE06 limits of bounded heat inputs and adaptive readings

All 1,328 synthetic cards retain both single-coordinate obstructions
when the heat input can be any signed waveform bounded by **1 mW over
six seconds**. The same conclusion holds when the next heat command
and sample time depend on earlier sensor readings. At either inherited
error budget, a common transcript is admissible for a 1.01% change in
core capacity and, in a separate comparison, a 1.01% change in bath
conductance. The other five coordinates stay fixed in each comparison.
[Derivation](../../../../successors/excitation-obstruction-v1/reference.md)

For each direction the proof bounds the difference of the two impulse
responses. Convolution then bounds separation at every observation
time. The midpoint of the two exact sensor temperatures is allowed
by both error intervals. Receiving that midpoint keeps the adaptive
policy on the same branch under either model. Lowering the total
absolute heat further tightens the bound.

| Absolute heat budget at 1 mW over six seconds, mJ | Largest core-capacity midpoint bound, K | Largest bath-conductance midpoint bound, K |
| --- | ---: | ---: |
| 1 | 1.549e-12 | 9.873e-12 |
| 3 | 2.508e-12 | 1.788e-11 |
| 6 | 2.589e-12 | 1.907e-11 |

Values in the table are rounded upward. Six millijoules is the
maximum absolute heat under the reference peak and time limits. At
the smaller reading error of 10^-7 K and the same peak, even the most
favorable card needs **more than 51.059 seconds** to get beyond the
two certified obstructions. Across the cards the resulting necessary
duration thresholds lie within 51.059 to 864.828 seconds, rounded
outward. At 10^-4 K the corresponding enclosure is 287.128 to
3442.938 seconds. These are conditions for avoiding the stated
counterexamples in the model. Identification beyond them remains
open. [Exact threshold ranges](excitation-obstruction-analysis.json)

The independent audit rebuilt 2,656 impulse factors, all 18,592
positive-step source identities, 5,312 adjacent duration enclosures,
and the complete peak and combined-budget decisions. Both runtime
replays reproduced the study and audit byte for byte. All 84 pilot
and 672 main native runs, three new FND-01 envelopes and the altered
report checks passed. [Audit](../../../../successors/excitation-obstruction-v1/results/audit.json) ·
[Portable evidence](excitation-obstruction-portable.json)

The result uses a known sensor heat port and gain, zero initial rise,
constant positive coefficients, and deterministic bounded error.
The earlier error-free identifiability result retains its exact
assumptions. Other observation ports, additional actuators, noise
calibration and physical measurement remain open. Storage Guard
deferred fresh export and installation. [Verification](excitation-obstruction-verification.json)
