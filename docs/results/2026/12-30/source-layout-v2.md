# AE-06 replay verification · 30 December 2026

The [v2 study](../../../../successors/source-layout-v2/README.md) recovered all 693 entries in [the published revision](https://github.com/alvarovillalbaa/coupled-flight-validation/tree/271fb6a93329dd394eb2cbf0c4da3a583fcddf55). An independent comparison checked the path set and every Git blob against the export. The [observations](../../../../successors/source-layout-v2/results/study.json) report zero mismatches. All five [negative controls](../../../../successors/source-layout-v2/test_controls.py) and 15 project unit tests passed.

The public verifier matched the original 12 study bindings and 105 projections. All three supported numerical replays and the independent sensor-lag audit matched byte for byte. Four content changes and a path traversal were rejected. The original source export passed on retry after an initial timeout. The 120-second limit was unchanged.

Use the [replay guide](../../../runbooks/frozen-replay.md) to reproduce the export. These checks cover the published software and synthetic evidence. The [study limitations](../../../../GAPS.md) still apply.
