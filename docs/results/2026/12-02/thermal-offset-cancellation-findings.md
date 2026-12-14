# Opposite heat pulses preserve core-capacity discrimination under an unknown sensor offset

At 1 mW peak power and ±10⁻⁷ K error per reading, a reading at
thermal equilibrium followed by one balanced excitation distinguishes
**467 of the 1,328 modeled pairs** at some finite duration. Two
opposite balanced excitations distinguish **775**, the same finite
set as a calibrated terminal reading. Both reads use the same
unknown constant offset. The second excitation starts from the
state left by the first, with its residual heat intact.

| Deadline (s) | Equilibrium reference and one excitation | Two opposite excitations |
|---:|---:|---:|
| 600 | 1 | 3 |
| 1,200 | 155 | 119 |
| 2,400 | 332 | 473 |
| 4,800 | 434 | 719 |
| 9,600 | 465 | 770 |
| 19,200 | 467 | 775 |

The equilibrium-reference column counts exact first-time brackets
whose one-second upper endpoint meets the deadline. The earliest
bracket is **594–595 s** and the latest is **10,537–10,538 s**.
The opposite-excitation column counts attaining waveforms from
the registered construction. The earliest witness finishes at
576 s and the latest at **14,852 s**. In 673 of the 775 cases, the
second block can start immediately. The other cases use a selected
zero-power wait, at most 1,024 s. These witness times are upper
bounds, with no global timing optimization for the two-block test.
[Exact per-pair contrasts, loss of discrimination and timing certificates](../../../../successors/thermal-offset-cancellation-v1/results/study.json)

The equilibrium read has no signal that distinguishes the models.
Differencing it with a heated reading cancels the constant bias
and doubles the necessary signal gap from 2ε to 4ε. Opposite
excitation can instead generate model gaps with different signs.
The signed solver includes the first block's residual contribution
in the second reading and verifies zero net port heat at both
read times. The global impulse bound excludes the other 553 pairs
at every duration. At ±10⁻⁴ K per reading, it excludes all 1,328
pairs under either method.
[Separation proof and registered model](../../../../successors/thermal-offset-cancellation-v1/README.md)

Independent signed propagation checked all 467 time brackets,
775 two-block witnesses, and 1,724 wait probes. The capture
replayed byte for byte in a read-only Gitless export. The native
pilot, main, analytic and contract checks also passed.

These are deterministic separations for a specified 1.01% change in
core heat capacity with the other five modeled parameters held fixed.
An actual sensor's drift and noise, bidirectional heat actuation,
and identification when multiple thermal parameters vary remain open.
[Verification](thermal-offset-cancellation-verification.json) ·
[Calibrated comparison](../11-28/balanced-heat-timing-findings.md)

```sh
python3.12 -B tools/verify_offset_export.py \
  --replay-python python3.11 \
  --freeze-sha256 12b778426103d0deac93baeb5efb1e6b5d698e8cbd4b0b8199dcf952f8523733 \
  --study-sha256 b53d60411f741787309e2dfbd72c4f32bf267b51e7cc778a21d1ebce3b5127f6
```
