# Working in coupled-flight-validation

Last updated: 2026-11-05

Implement AE-06 only. Read README.md, docs/references/model.md and the selected
experiments/*-protocol.json. Runtime is offline, Python standard library only.
Preserve frozen inputs, source bindings and results; corrections after freezing
require a new study version. Synthetic reference solvers are not observations.
No flight control, hardware, provider calls or certification claims.

Required numerical checks: T2 unit fixtures, analytic verification, pilot/main
replay, analysis --check, FND-01 interchange checks, gitless network-denied source
export, and git diff --check. Reuse existing interpreters; no installs or large
builds while Storage Guard fails. Canonical evidence lives in docs/results/.

For frozen commands, follow the [replay guide](docs/runbooks/frozen-replay.md).
Preserve the [source-layout-v2 freeze](successors/source-layout-v2/freeze.json) and prior evidence.
