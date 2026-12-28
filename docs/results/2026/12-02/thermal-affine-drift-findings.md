# Three balanced heat blocks cancel linear sensor drift

At 1 mW peak power and ±10⁻⁷ K error per reading, the three-read
contrast distinguishes **775 of 1,328 modeled core-capacity pairs**
despite an arbitrary sensor offset and linear drift in each hypothesis.
This retains the entire finite set from the calibrated-terminal and
constant-offset experiments. Each experiment holds the other five
thermal parameters fixed and compares a 1.01% change in core capacity.
[Frozen protocol](../../../../successors/thermal-affine-drift-v1/README.md)

The three blocks apply each pair's inherited balanced waveform, its
sign reversal, and the original waveform. Each read is at a block end.
Equal waits make the readings equally spaced, so the normalized second
difference cancels the affine bias. Thermal state carries through the
waits and across the three blocks. Net port heat is zero at each read.
Two readings at distinct times always permit overlap when both the
offset and the drift slope are unbounded.

| Deadline (s) | Two reads, constant offset | Three reads, linear drift |
|---:|---:|---:|
| 600 | 3 | 0 |
| 1,200 | 119 | 9 |
| 2,400 | 473 | 222 |
| 4,800 | 719 | 591 |
| 9,600 | 770 | 751 |
| 19,200 | 775 | 774 |
| 38,400 | 775 | 775 |

The three-block witnesses finish between **864 and 22,278 s**.
Of the 775 cases, 653 require no waits. The largest chosen wait is
2,048 s between each block. Completion times are constructive upper
bounds in the tested waveform family. The inherited impulse bound
excludes all other 553 pairs at any duration at ±10⁻⁷ K. At ±10⁻⁴ K it
excludes all 1,328 pairs.
[Exact clocks, waits and interval certificates](../../../../successors/thermal-affine-drift-v1/results/study.json)

The archived two-read waveforms are sensitive to even the small drift
rates in this model. The table bounds the allowed slope magnitude
separately for each hypothesis. Overlap means those fixed readings
can be made identical with admitted biases and errors. The slope grid
represents the bounds selected for the model sensitivity.

| Drift allowance (µK/h) | Two-read separation | Two-read overlap |
|---:|---:|---:|
| 0 | 775 | 0 |
| 0.000036 | 766 | 9 |
| 0.00036 | 745 | 30 |
| 0.0036 | 649 | 126 |
| 0.036 | 286 | 489 |
| 0.36 | 28 | 747 |

An independent signed solver checked all 1,919 wait probes and 775
archived two-read controls, reconstructing the continuous history
through each read. The capture replayed byte for byte in a read-only
Gitless export. The native unit, pilot/main, analytic and contract
checks passed.
[Verification](thermal-affine-drift-verification.json) ·
[Constant-offset predecessor](thermal-offset-cancellation-findings.md)

These are deterministic results for an authored thermal model and
pair-specific waveforms. Identification with simultaneous changes in
multiple parameters, nonlinear sensor drift, measured noise, and
experimental control of signed heat remain open.

## Reproduce the verification

```sh
python3.12 -B tools/verify_drift_export.py \
  --freeze-sha256 86b2d16500dbdb9f2db7d5ede4e0507faa83b51243e9de5d1a3f9c7a84e655e5 \
  --study-sha256 2731a44faf88427e98047556d1e08c62d6d798c751de214027e08bb9909c6437 \
  --replay-python python3.11 --audit-python python3.12
```
