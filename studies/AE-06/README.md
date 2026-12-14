# AE-06 · Does the aircraft mass result transfer?

**Increasing installation volume by 50% rescued none of four failed
hydrogen combustion cases on the shaft profiles. It rescued seven of 35
failed commercial hydrogen jet cases.** The conclusion about volume
does not transfer between these models. Each rescued jet case was a
1,500 km scenario. Even after counting the unchanged tube-and-wing
reference only once per distance, four of 26 distinct failures cleared
the screen. Enlarging the volume envelope assumes no mass or drag penalty.
It isolates a constraint and does not propose a physical modification.

## What changes with installed mass

The [independent calculation](run.py) reproduced all 96 selected shaft
screens and 144 commercial screens in the main exports. The former comprise
12 mission pairs with four arms from each of AE-03-E and AE-03-H2. The
conventional baseline is checked twice per pair. Of those 96 entries,
50 passed conditionally, 22 failed, and 24 fell outside model support.
Six battery cases passed with prescribed power and failed once the
added mass increased demand. Doubling specific energy restored four of
12 nominal electric profiles. Doubling drive specific power restored zero.

For commercial aircraft the original model included installed hardware
in a fixed baseline mass. A follow-up isolates an omitted integration
burden on each novel concept equal to 3% of its final departure mass,
including the additional fuel and containment this mass requires.
The value is an authored stress, without a measured engine mass map.

| Kerosene concept | Original ≥5% savings | After mass charge | On identical surviving pairs |
|---|---:|---:|---:|
| Slender wing | 4 / 12 | 3 / 10 | 4 → 3 of 10 |
| Blended body | 11 / 12 | 6 / 10 | 9 → 6 of 10 |

Each arm lost two 5,000 km comparisons to its mass ceiling. Both include
the weight-growth and off-design cases. Loss of common support is
reported separately from changes in savings on surviving cases.

## Independent calculation

[The protocol](protocol.json) defines the producer hashes, selected
comparisons and tolerances. [The compact projection](portable.json)
holds the required input and outcome fields, including the original pilot
and main cohorts. [The exporter](export.py) verifies the three original
result hashes, producer identity and all consumed source fields before
extracting them. No producer code is imported. Both the SHA-256 pin
and the stored study digests guard against unintended input drift.
The source runs already existed when this protocol was written.

- **Shaft profiles.** Bound the closed installed mass as FC/(R − C), where
  F is non-propulsion mass, C the alternative mass at prescribed power
  and R the baseline departure mass. Carry the rounding intervals of C
  and R through the calculation and test the original power scale,
  mass and volume constraints. Volume comes from the producer ledger.
  Propulsion efficiencies and thermal balances are outside this check.
- **Commercial aircraft.** Independently integrate cruise mass loss with
  the implicit midpoint rule. Solve departure mass by algebraic closure,
  including the incremental mass fraction. Retain battery mass during
  flight. Increasing distance subdivisions from 1,024 to 4,096 changed
  departure mass by at most 0.000047 kg. Maximum absolute differences
  against printed results were 0.00056 kg in departure mass, 0.000050 m³
  in volume and 0.000000050 MJ per passenger-km in energy. All differences
  were within the protocol's numerical and display tolerances.
- **Applicability.** Reject direct shaft-to-jet and jet-to-shaft demand
  transfers, plus an altered projection. Compare only the effect of a
  dimensionless intervention within each native model. The two domains
  differ in payload, geometry, reserve and treatment of fuel burn.

No claim of independent measurements, a qualified installation, or
operational airworthiness follows. The [full results](result.json)
retain failures, unsupported cases, missed pairs and the rejection probes.

## Reproduction

From this directory, the first two commands use only the consumer files.
The last additionally requires the original three studies in the same
AEROSPACE workspace.

```sh
python3.12 -B run.py --verify
python3.12 -B test_replay.py
python3.12 -B export.py --source-root ../../.. --verify
```

Local replay and the four control tests passed on Python 3.11 and 3.12.
The Python 3.12 replay also passed with socket and subprocess events
denied and file reads restricted to the interpreter library and five
specified study files. No fresh installation or separate on-disk checkout
was produced.
