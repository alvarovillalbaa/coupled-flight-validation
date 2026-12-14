# Fixed heat schedules for core-capacity readout

The [polynomial-drift study](thermal-polynomial-drift-findings.md) retained
775 separating pairs at ±100 nK per reading by selecting a waveform for
each pair. This successor freezes common symmetric pulses and waits before
the calculation. It measures the coverage and precision cost of that shared
catalogue on the same pair bank.

| Bias degree | Fixed schedules used | Pairs separated at ±100 nK | Best uniform critical error halfwidth across 775 pairs | Run time |
|---|---:|---:|---:|---:|
| Quadratic | 1 | 562 | ≈4.752 nK | 9,600 s |
| Quadratic | Up to 2 | 684 | ≈54.878 nK | 14,400 s |
| Quadratic | All 11 | 703 | ≈71.312 nK | 140,700 s |
| Cubic | 1 | 562 | ≈4.752 nK | 12,000 s |
| Cubic | Up to 2 | 684 | ≈55.008 nK | 18,000 s |
| Cubic | All 9 | 705 | ≈71.647 nK | 87,000 s |

Within each degree, the same selections maximize nominal coverage and
certify the lower bound on uniform precision for the one- and two-schedule
budgets. The single schedule uses 2,400 s blocks and zero wait. The two-run
selection adds a separate 1,200 s block run with zero wait. Blocks reverse
polarity in succession, with each half at 1 mW in absolute value. Time sums
exclude the return to equilibrium before another run. Two runs gain 122
nominal pairs at each degree. The quadratic and cubic two-run selections
share 682 covered pairs.

The critical halfwidth is the largest error boundary for simultaneous
separation of all 775 pairs within a schedule budget. Strict discrimination
requires an error below that boundary. In particular, ±54.87 nK and
±55.00 nK are sufficient in the two-run quadratic and cubic cases,
respectively. The intervals in the captured result bound the global optimum
within the registered catalogue. Both full-catalogue ceilings fall below
100 nK. At that error, 72 quadratic and 70 cubic cases among the 775 retain
overlapping read vectors even with every registered schedule. The other
553 pairs retain their nominal all-duration obstruction, and all 1,328
retain the ±100 µK control obstruction. The precision result below
100 nK evaluates only the previously separable 775 pairs.

The independent solver integrated 15,500 complete heat histories,
reclassified all 1,328 pairs and checked all 113 scored schedule subsets
across the two drift degrees. Replay in the read-only, network-denied
Gitless export reproduced the capture byte for byte. The two successor unit
tests, 15 base unit tests, analytic checks, pilot/main replays and analysis
checks passed. The existing FND-01 validator accepted 12 base envelopes
and their linked bundle and rejected all three tamper controls.

The result uses exact read clocks, independent equilibrium resets,
arbitrary additive bias of the tested polynomial degree in each run, and
bounded errors at individual reads. The power and other model parameters
are stipulated. Physical noise, achievable timing and bidirectional heat
actuation, and discrimination with simultaneous unknown parameter changes
remain open.

[Frozen protocol](../../../../successors/thermal-common-readout-v1/README.md) ·
[First study result](../../../../successors/thermal-common-readout-v1/results/study.json) ·
[Verification](thermal-common-readout-verification.json)

## Reproduce the verification

```sh
python3.12 -B tools/verify_common_readout_export.py \
  --freeze-sha256 a982e24635d47cbcdfcb1b86cb93fe015761f31720fbde92b7aa306c2ca4fb04 \
  --study-sha256 6292d14511cc7ae9142632c72140c071f1672aff0526c23d28fa1742a350844d \
  --replay-python python3 --audit-python python3.12
```
