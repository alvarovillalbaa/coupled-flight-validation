# Finite cooling ramps and sampled temperature separation

The [protocol](protocol.json), [inputs](inputs.json) and [derivation](reference.md)
replace the ideal cooling step by three finite ramps in all2304parent slots.
All6912ramp scenarios and27648authored-error views retain aliases and self-only
controls. Positive-heat endpoint twins receive five finite temperature samples.
Primary directed state enclosures are checked by a separate higher-order scalar
cubic calculation. No derivative measurement or native model admission occurs.

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
```

First outputs are exclusive;frozen science changes require a successor/deviation.
The candidate-dependent clock,ramp durations and readout-error boxes are authored
design sensitivities,not physical sensor/actuator specifications or validated
error coverage. Source aliases and earlier results remain immutable. No new
measurement,source copy,installation,publication,hardware or operating authority.
