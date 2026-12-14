# Calibrated finite-error parameter-box obstructions

This locally frozen mathematical successor retains all 1,328 old thermal cards
and supplies explicit common-observation-center witnesses against a uniform
1 % relative parameter-box diameter. Known heat, clock, gain, topology and zero
physical initial rises remain assumptions. All six positive parameters may vary;
an independently fixed capacity or conductance excludes the scaling family.

At error half-width 1e-7 K, 848 cards have a checked refutation and 480 remain
unrefuted by this construction. At 1e-4 K, all 1,328 have a refutation. Old
numerical refusals are unchanged. A separate scale-1.0101 probe supplies a
literal witness for every card. None of these conclusions concerns point
estimation error or every possible observed center.

Read the [derivation](reference.md), [frozen protocol](protocol.json),
[study](results/study.json), [separate audit](results/audit.json),
[findings](../../docs/results/2026/11-22/scale-obstruction-findings.md),
[exact tables and analysis](../../docs/results/2026/11-22/scale-obstruction-analysis.json)
and [owner receipt](../../docs/results/2026/11-22/scale-obstruction-verification.json).
The [old sufficient radii](../noise-radius-v1/README.md) and ideal uniqueness
remain valid; this necessary one-direction bound does not close their gap.

Replays use existing Python 3.11/3.12 interpreters, standard library only:

```sh
python3 -B -m unittest discover -s successors/scale-obstruction-v1/tests/unit
python3 -B tools/analyze_scale_obstruction.py --check
python3 -B tools/check_scale_obstruction.py negative --check
python3 -B tools/check_scale_obstruction.py contracts --check
```

Study/audit replay also requires the exact freeze/study/audit SHA-256 pins in
the analysis record. Captures are exclusive and must never be rerun over first
outcomes. Frozen science changes require a successor and deviation record.
No new forward synthesis, observations, physical calibration, downstream
admission, flight qualification, installation, publication or laptop merge.
