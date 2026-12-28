# AE06 heat-loading sensor ambiguity

The [protocol](protocol.json),[inputs](inputs.json),[derivation](reference.md)
and [source review](source-review.json) extend the previous nonloading sensor
with an authored physical sensor capacity and surface coupling. This changes
the topology explicitly, while preserving all older models and outcomes.

After local freezing, using existing Python3.11+stdlib runtimes:

```sh
python3.11 -B study.py capture --freeze-sha256 FREEZE
python3.11 -B audit.py capture --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B study.py replay --freeze-sha256 FREEZE --study-sha256 STUDY
python3.11 -B audit.py replay --freeze-sha256 FREEZE --study-sha256 STUDY --audit-sha256 AUDIT
python3.11 -B -m unittest discover -s tests
```

First outputs refuse overwriting. The [findings](../../docs/results/2026/11-19/sensor-loading-findings.md)
and [verification receipt](../../docs/results/2026/11-19/sensor-loading-verification.json)
retain every case, additional-information assumption and hidden-core ambiguity.
No physical parameter identification or full feedback equivalence follows.
