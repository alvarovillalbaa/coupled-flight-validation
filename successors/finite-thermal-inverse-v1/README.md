# AE-06 finite thermal inverse, version1.0.0

One calibrated sensor-heat step and seven uniform sensor readings in the known
positive three-node network. Read [the derivation and limits](reference.md) and
[protocol](protocol.json). The locally frozen primary synthesizes the complete
older cohort and applies a source-free interval inverse; the separate auditor
checks response enclosures and inverse certificates. Unknown physical initial
state is an explicit counterexample. Error-box overlap and numerical refusal
remain separate outcomes. No observations or physical calibration are added.

Run from the owner with an existing interpreter, PYTHONDONTWRITEBYTECODE=1:

    python -B -m unittest discover -s successors/finite-thermal-inverse-v1/tests
    python -B successors/finite-thermal-inverse-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
    python -B successors/finite-thermal-inverse-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT

Use the hashes in the [owner findings](../../docs/results/2026/11-21/finite-thermal-inverse-findings.md).
Capture creates immutable outputs; replay compares canonical bytes. No installed
dependency, source copy, native admission, hardware or publication is implied.
The old scientific source and first outcomes stay untouched. Source export and
fresh installation remain subject to the workspace Storage Guard.
