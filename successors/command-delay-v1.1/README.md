# Integer command-delay sweep

The [first study](../command-delay-v1/README.md) froze 0, 1, 4 and 8 s.
This successor adds 2, 3, 5, 6 and 7 s and repeats the control. It reuses the
same 224 synthetic cases, numerical steps, one-node power model, native sensor
faults and completion rule. The inherited receipt pins prior runs and source.

The comparison uses each case's zero-delay tracking RMSE and the 5 m tracking
threshold in the native main protocol. Both RK4 steps and independent Heun
must put the increment above 5 m for an agreed exceedance. First exceedance
refers to the tested integer grid. Conclusions apply to this synthetic
controller and input set. Fractional delays, physical latency distributions
and operating limits require separate evidence.

From the repository root, replay and audit with the frozen hashes printed in
the [findings](../../docs/results/2026/12-02/command-delay-findings.md).

```sh
python3.11 -B tools/verify_command_delay_sweep_export.py \
  --freeze-sha256 "$FREEZE_SHA256" --study-sha256 "$STUDY_SHA256" \
  --replay-python "$(command -v python3.11)" --audit-python "$(command -v python3.12)"
```
