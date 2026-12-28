# Finite sensor-heat readout and conditional alias discrimination

Version `ae06/finite-sensor-heat/1.0.0`,2026-11-20.

The [protocol](protocol.json),[inputs](inputs.json) and [derivation](reference.md)
retain all576 old source cases,1152 setting roles and1944 witness roles.
Fixed sensor-heat steps and finite temperature readings replace complete ideal
transfer observations only in a new conditional model question. Exact DC is
a separate infinite-time reference,not a late sample or a measured transfer.

The [study](results/study.json),[audit](results/audit.json),
[findings](../../docs/results/2026/11-20/finite-sensor-heat-findings.md) and
[verification](../../docs/results/2026/11-20/finite-sensor-heat-verification.json)
retain every response,control,pair,noise decision and arithmetic uncertainty.
The [parent](../dual-heating-v1/README.md) owns the complete-transfer theorem
and unknown-heat-gain scale aliases;all earlier outcomes stay unchanged.

```sh
python3 -B -m unittest discover -s successors/finite-sensor-heat-v1/tests/unit
python3 -B successors/finite-sensor-heat-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/finite-sensor-heat-v1/audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Use exact pins from verification. This is pair discrimination on a frozen
authored cohort,not global finite-sample identification,physical noise coverage,
calibrated heat delivery,an optimal experiment or hardware instructions. No
physical validation,native admission,publication or operating authority follows.
