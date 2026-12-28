# Finite sensor response in the thermal inverse problem

Version: `ae06/sensor-lag-identifiability/1.0.0`.

The [protocol](protocol.json) fixes three authored transfer functions and all
18 inverse slots before calculation. The [derivation](reference.md) explains
the pole assignments and the conditional six-triple upper bound.

The [source binding](source-binding.json) and [freeze](freeze.json) precede the
first [capture](results/study.json) and [independent audit](results/audit.json).

```sh
python3 -B -m unittest discover -s successors/sensor-lag-identifiability-v1/tests
python3 -B successors/sensor-lag-identifiability-v1/study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3 -B successors/sensor-lag-identifiability-v1/audit.py audit-replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

This is an isolated prescribed-heat subsystem with a nonloading readout lag.
It does not modify the full aircraft simulator or identify physical parameters.
Original frozen studies and outcomes remain unchanged.
