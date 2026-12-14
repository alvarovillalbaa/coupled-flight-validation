# Paired cooling and unknown sensor lag

Read [inputs](inputs.json), [protocol](protocol.json), [derivation](reference.md),
[source bindings](source-binding.json) and
[findings](../../docs/results/2026/11-19/paired-cooling-findings.md).
The exact two-condition inverse recovers both capacities, internal conductance
and a nonloading sensor time constant without prescribing a capacity split.
Repeated cooling and independently perturbed coefficient pairs stay explicit.

From this directory, use the actual SHA256 pins in the
[verification receipt](../../docs/results/2026/11-19/paired-cooling-verification.json):

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
python3.11 -B -m unittest discover -s tests
```

Ideal coefficient identification is not a noisy-data calibration method.
Physical parameter identification, error coverage, full feedback equivalence
and operating authority remain unverified.
