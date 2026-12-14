# Two heat inputs and one loaded temperature readout

Version `ae06/dual-heating/1.0.0`, 2026-11-20.

This successor changes the experiment by adding a separately calibrated heat
input at the sensor node of the positive core/surface/sensor model. It asks
whether two exact, absolutely normalized transfers at one cooling setting
identify all six capacities/conductances, including cooling. The inverse sees
only those transfer coefficients. A separate unknown-heat-gain family records
what fails without an independent absolute heat or thermal scale.

The [protocol](protocol.json), [derivation](reference.md) and
[deviation](deviation.md) keep all 576 exposed source cases and both old setting
roles. See [study](results/study.json), [audit](results/audit.json),
[findings](../../docs/results/2026/11-20/dual-heating-findings.md) and
[verification](../../docs/results/2026/11-20/dual-heating-verification.json).
No physical parameter, finite noisy experiment or hardware procedure is qualified.

```sh
python3 -B -m unittest discover -s successors/dual-heating-v1/tests/unit
python3 -B successors/dual-heating-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/dual-heating-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Use verification pins. Existing standard-library runtimes suffice; no installation
or source acquisition is needed. Shared model/source/arithmetic and independent
matrix/division checks remain distinct from physical validation or a formal proof
checker. Source export/fresh installation remain storage-gated.
