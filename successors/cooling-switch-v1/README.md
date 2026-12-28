# Within-test cooling and sensor ambiguity

The [protocol](protocol.json), [inputs](inputs.json) and [derivation](reference.md)
add a known cooling change to the parent's prescribed-heat three-node model.
All 576 source cases and 2,304 switch slots remain, with exact output derivatives
through order six. Unequal-time endpoint twins can be distinguished by a
curvature jump; the equal-time open continuum remains an all-time output alias.
Zero heat and repeated cooling are explicit negative controls.

The independent scalar-ODE audit imports neither primary state model nor
selector. Execution is offline and standard-library only. First outputs are
exclusive; frozen scientific changes require a successor and deviation. All
parent inverse results, ambiguity witnesses and native studies remain intact.

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

Readouts are authored ideal derivatives. No physical sensor identification,
finite-time trajectory, measured derivative noise, actuator bandwidth, full
electrothermal/motion equivalence or operating authority follows.
