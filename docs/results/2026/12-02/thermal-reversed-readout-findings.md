# Reversed heat trials with shared sensor drift

Two equilibrium-reset trials of the same heat schedule, with opposite input
signs, separate 565 of the 775 candidate core-capacity pairs at ±100 nK per
read. The [fixed-schedule study](thermal-common-readout-findings.md) separated
562 with one trial and 684 with two different schedules under independent
drift. Repeating the same schedule with two independent drift polynomials
recovers exactly its one-run result. With shared drift in absolute time, the
reversal retains every one-run separation and adds three. The new quadratic
pair indices are 689, 1252 and 1316. The cubic indices are 333, 1013 and 1252.
Within each degree those additions persist with either modeled reset gap and
with an arbitrary readout offset jump at the second trial.

| Drift degree | Gap between trials | Bias across trials | Pairs at ±100 nK | Elapsed time for 565 pairs (s) | Best uniform critical halfwidth (nK) |
|---|---|---|---:|---:|---:|
| Quadratic | Zero | Common polynomial | 565 | 19,200 | 8.542168–8.542170 |
| Quadratic | Zero | Common polynomial and step | 565 | 19,200 | 8.230540–8.230541 |
| Quadratic | One run | Common polynomial | 565 | 28,800 | 8.067758–8.067759 |
| Quadratic | One run | Common polynomial and step | 565 | 28,800 | 7.830047–7.830048 |
| Cubic | Zero | Common polynomial | 565 | 24,000 | 8.351154–8.351155 |
| Cubic | Zero | Common polynomial and step | 565 | 24,000 | 4.848768–4.848769 |
| Cubic | One run | Common polynomial | 565 | 36,000 | 8.246226–8.246228 |
| Cubic | One run | Common polynomial and step | 565 | 36,000 | 4.752411–4.752412 |

The uniform critical halfwidth is the error boundary for separating all 775
pairs with a single choice of reversed schedule. Separation is strict below
that boundary. The 565-pair schedule uses 2,400 s blocks and zero wait
between blocks. The schedule optimizing uniform precision uses 1,200 s
blocks and zero wait, except for cubic drift with a step and the longer
reset gap, which uses the 2,400 s blocks. A reset offset therefore has a
substantial effect on the hardest cubic pairs even though nominal coverage
stays at 565. The earlier two distinct schedules reach approximately 54.878
and 55.008 nK for quadratic and cubic drift, respectively, with active
durations of 14,400 and 18,000 s before any time for reset. The result
compares choices within the frozen schedule catalogue.

The solver bounds the maximum contrast over all minimal supports that
annihilate the absolute-time polynomial and, when allowed, the indicator
for the second run. The independent solver reconstructs both signed heat
histories in chronological order and recovers the contrast bank by rational
elimination. The 553 pairs excluded at nominal error by the signed-input
amplitude bound retain their all-duration exclusion. All 1,328 pairs retain
the corresponding ±100 µK exclusion.

The audit independently checked 31,000 trial histories, 62,000 pair and
schedule radii and 80 readout designs. Python 3.11 reproduced the frozen
study byte for byte and Python 3.12 ran the audit. Both ran in a read-only,
network-denied Gitless export. Each rejected the corresponding wrong pin.
The 15 native unit fixtures, analytic checks, pilot and main replays,
analysis checks, FND-01 validation and base Gitless export also passed.

The model stipulates two exact equilibrium starts, exact read times, signed
heat inputs at a peak magnitude of 1 mW and a fixed additive error bound
per read. Achievable reset times, actuator response, sensor stability across
real trials and discrimination with multiple unknown thermal parameters
remain unverified. Sub-nanokelvin digits report the numerical enclosure
under these assumptions.

[Frozen method](../../../../successors/thermal-reversed-readout-v1/README.md) ·
[First study result](../../../../successors/thermal-reversed-readout-v1/results/study.json) ·
[Verification](thermal-reversed-readout-verification.json)

## Reproduce the verification

```sh
python3.12 -B tools/verify_thermal_reversal_export.py \
  --freeze-sha256 8625d95141fae392fa6b59e488a19fc6968aa5be144c20d4b175b3f3e64f9207 \
  --study-sha256 11c8b0a6b21f685e116443fc6340faf2fae05da3290ace2fed1387206fd4d6d8 \
  --replay-python python3.11 --audit-python python3.12
```
