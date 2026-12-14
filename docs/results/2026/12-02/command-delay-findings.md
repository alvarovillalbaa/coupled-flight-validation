# Command delay and altitude tracking in AE-06

The original coupled model delays sensor readings and applies the
controller's climb request immediately. This study inserts a pure command
transport delay before power demand is calculated. It retains all 224 main
cases, the one-node battery and thermal equations, power limits, the sensor
faults and the completion rule. Each comparison uses the same scenario
with zero command delay. The frozen first study covers 0, 1, 4 and 8 s.
Its successor fills the missing integer delays. [Native model](../../../references/model.md) ·
[First study](../../../../successors/command-delay-v1/README.md) ·
[Integer sweep](../../../../successors/command-delay-v1.1/README.md)

## What changed in the simulation

FIFO delays all commands, including the neutral command issued on stale
input. Local neutral clears the queue and applies zero requested climb
at the first fallback controller tick. It holds that request during
fallback, then resumes delayed transport. A zero climb request still
passes through the power and motion equations, where available shaft power
can remain below the model's hover demand.

The table counts cases where the increase in altitude tracking RMSE was
strictly greater than 5 m at both RK4 steps and with Heun. Each column
has 224 cases at each delay.

| Delay | FIFO | Local neutral |
|---:|---:|---:|
| 1–4 s | 0 at each delay | 0 at each delay |
| 5 s | 1 | 1 |
| 6 s | 78 | 78 |
| 7 s | 82 | 82 |
| 8 s | 116 | 148 |

The first exceedance was the hot-resistive case
`main-w7-hot_resistive-h1r0` at 5 s with either policy. At 8 s,
the difference in the two counts came from all 32 gust-localization
cases. In that family the local policy raised the fine-step RMSE by up
to 6.058 m relative to FIFO. In a delay-and-derating case at 4 s,
local neutral reduced fine-step RMSE by 0.415 m relative to FIFO.
All methods completed the same 133 cases under the native rule, which
requires reaching the full duration, ending within 10 m of target
and staying within the temperature limit. The binary endpoint measure
misses the tracking degradation during these runs.

At 8 s the greatest FIFO integral of absolute non-neutral climb request
during fallback was 16.387 m, in `main-w4-gust_localization-h0r0`.
Local neutral kept that integral at zero on every tested run. Its units
are metres because the integrand is a requested speed. The motion
response also depends on power limits, prior state and forcing.

For equal-duration runs of the same case, subtracting the vertical motion
equations cancels gust and base shaft demand. With motion time constant
`τ`, the result is `Δz + τ Δvz = ΔEshaft / (m g)`, where each difference
is relative to the zero-delay control. This links changes in endpoint
altitude and speed to the shaft-energy difference even when the plant
reaches a power cap. The audit checks the identity against the integrated
states and power ledger for all 10,752 paired runs. The largest residual
was 1.03 × 10⁻¹¹ m.

## Verification

The joined roster contains 7,616 valid RK4 runs across 17 methods. All
224 fine-step zero-delay controls reproduce the archived native result
exactly. Independent reconstruction matches 3,808 applied-command tapes.
All 3,808 Heun comparisons agree with both RK4 steps on the completion
classification and the 5 m tracking comparison. The largest normalized
energy, heat or charge balance residual was 2.14 × 10⁻¹⁴.

A Gitless source stage reproduced the uncompressed result byte for byte
in Python 3.11 and completed the independent audit in Python 3.12. Both
processes rejected incorrect input hashes. The native pilot and main
replay, reference checks and contract verification also passed.

## Evidence boundary

The 5 m increment is the main protocol's tracking comparison threshold.
The 5 s result is its first crossing on the tested integer grid. Fractional
delays, timing distributions, actual actuator response, sensor-loss
behavior and aircraft measurements remain open. The sweep describes
software behavior in the authored vertical proxy.

| Frozen payload | SHA-256 |
|---|---|
| First freeze | `e6966d34e7abc1f3cfcbe7d53f0c721102018ec1b34aedabeb2640db38e20e3b` |
| First outcome | `b09accb602f56b714144b07f8c341e27c5d38b8bc0561e3be8af9a621f4cf168` |
| Sweep freeze | `2412d1d58eeef05469dc903cbd7750341451efbc0bbe71362190b06aceeb5c9c` |
| Sweep outcome | `d8e0fe3b96da8d3b7de745fc7361b3b79fdc7ae6bc73348ae705663ce2ef7a80` |

[First verification](command-delay-first-verification.json) ·
[Joined verification](command-delay-verification.json)
