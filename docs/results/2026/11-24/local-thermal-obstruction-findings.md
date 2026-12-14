# Single-parameter changes defeat the thermal interval guarantee

The existing seven readings cannot guarantee a 1 % relative interval
diameter at 10⁻⁷ K error per reading on any of the 1,328 synthetic
configurations. Raising core heat capacity by 1.01 % yields an admissible
shared observation for all 1,328 even with the other five parameters known.
Raising bath conductance by 1.01 % gives the same result in a separate
comparison. The two comparisons can use different observation centers.

| Error budget per reading | Core capacity alone | Bath conductance alone | Common scaling | Additional cards with a witness |
| --- | ---: | ---: | ---: | ---: |
| 10⁻⁷ K | 1,328 | 1,328 | 848 | 480 |
| 10⁻⁴ K | 1,328 | 1,328 | 1,328 | 0 |

Across the cohort the largest certified covering radius was about
2.589 × 10⁻¹² K for core capacity and 1.907 × 10⁻¹¹ K for bath conductance.
These are conservative error budgets sufficient for the constructed
counterexamples. The exact minimum errors at which other alternatives
can share an observation remain unknown. The archived radii include
the width of the inherited reading enclosures.

The study uses the original 1 mW sensor heat step, zero initial
temperature rises and readings at integer seconds from 0 to 6. The
comparison assumes positive constant parameters, a fixed three-node
network, known gains and times, and deterministic bounded reading
error. Positivity bounds the propagation from the affected node back
to the sensor. The resulting sensor-difference caps grow as the
fifth power of elapsed time for core capacity and the fourth for bath
conductance. The proof and exact units are in the
[derivation](../../../../successors/local-thermal-obstruction-v1/reference.md).

The audit independently rebuilt both perturbation formulas, 18,592
sample covers, 55,776 endpoint inclusions and all 5,312 budget decisions.
Seven controls per runtime include eight certificate alterations.
First capture and complete Python 3.11 and 3.12 replays agree exactly.
Four FND-01 envelopes pass with sixteen altered-artifact refusals.
The original AE06 checks also pass.

This was a local freeze over exposed synthetic sources, without new
specimens or observations. Each witness establishes failure of the
uniform interval guarantee for at least one admissible observation.
The result leaves point-estimator performance, true minimum noise
thresholds, alternative excitation schedules and physical sensor
requirements open. Fresh source export and installation were skipped
under the workspace storage reserve.

[Study](../../../../successors/local-thermal-obstruction-v1/results/study.json)
· [Audit](../../../../successors/local-thermal-obstruction-v1/results/audit.json)
· [Exact radius ranges](local-thermal-obstruction-analysis.json)
· [FND-01 checks](local-thermal-obstruction-fnd.json)
· [Verification](local-thermal-obstruction-verification.json)
