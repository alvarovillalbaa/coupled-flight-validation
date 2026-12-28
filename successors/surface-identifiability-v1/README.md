# Surface-temperature parameter ambiguity

Version: `ae06/surface-identifiability/1.0.0`.

This successor asks what the native 60/40 two-node thermal topology identifies
when heat input and constant convection are known. It constructs an exact
capacity/conductance pair with the same zero-state surface transfer function,
then tests a core-temperature channel and a second independently known cooling
condition. The same paired parameters are retained across both conditions.

The [derivation](reference.md) states the assumptions, inverse fold, practical
error rectangles and extra-information conditions. The [protocol](protocol.json)
registers 19 cards, three heat profiles and 684 primary trajectory solves.
Two fold controls retain identical parameters; they are not distinct hypotheses.
The native card and 6/12/24 W/K sensitivity views remain uncalibrated anchors.
Other ratios, capacities and heat profiles are authored analytical controls.

Reproduce with an existing Python 3.11+ runtime, from the repository root:

```sh
python3 -B -m unittest discover -s successors/surface-identifiability-v1/tests
python3 -B successors/surface-identifiability-v1/study.py replay-study
python3 -B successors/surface-identifiability-v1/study.py replay-audit
```

`freeze`, `capture` and `audit` exclusively create first artifacts and refuse
overwriting. The [freeze](freeze.json) binds computation and source/input
boundaries. The [primary result](results/study.json) retains every registered
condition and step. The [independent audit](results/audit.json) solves the
eliminated scalar ODE with Decimal80 exponentials and verifies direct rational
identities and native thermal rates without importing the new primary modules.
The topology/derivation is shared; this is not a formal proof or physical test.

Original coupled flight studies, cards and bounded-observation v2 stay unchanged.
The prescribed heat and constant h assumptions isolate this subsystem; they do
not prove indistinguishability of the full temperature-dependent electrical and
motion feedback system. Sampled thermal differences are not continuous bounds.
Error budgets are hypothetical sensitivity boxes, not metrology coverage.

No physical parameter fit, new observations, untouched holdout, sensor bandwidth
or calibration claim, operating authority, flight operation or aircraft validation
is introduced. The original measurement plan remains pending. Source export and
fresh installation remain unexecuted while Storage Guard fails.
