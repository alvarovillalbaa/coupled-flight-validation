# Core heat capacity can be distinguished with zero net sensor-port heat

At a **1 mW** peak and a **10⁻⁷ K** reading-error bound, balanced port
heat distinguishes the same **775 of 1,328 model pairs** as the
unrestricted signed test. The remaining 553 pairs stay ambiguous
at any duration. Every tested pair stays ambiguous at **10⁻⁴ K**.
Each pair differs only by an increase of 1.01% in core heat capacity.
[Parent pair classification](../11-25/core-capacity-peak-findings.md) ·
[Exact heat ledgers](../../../../successors/balanced-sensor-heat-v1/results/study.json)

The 775 balancing waveforms end between **522.5 s and 12,813.5 s**.
The first compensating pulse is immediately followed by the original
waveform in 261 cards. The other 514 have a zero-power wait. Each
waveform has zero algebraic port heat and accumulates **0.284–6.6525 J**
when the heat magnitude is integrated instead.

| Deadline (s) | Certified separable | Certified excluded through that time | Open at that deadline |
| ---: | ---: | ---: | ---: |
| 300 | 0 | 1,209 | 119 |
| 600 | 9 | 939 | 380 |
| 1,200 | 295 | 717 | 316 |
| 2,400 | 617 | 575 | 136 |
| 4,800 | 688 | 553 | 87 |
| 9,600 | 762 | 553 | 13 |
| 19,200 | 775 | 553 | 0 |

The lower time bound inherits the unrestricted waveform exclusion.
The upper bound is the end time of a specific balanced waveform.
The added pulse cancels the original net heat, and the zero-power
gap gives its contribution time to decay before the read. This
constructs a finite balanced witness for every strict unrestricted
separation. The reported witnesses use the registered wait grid.
The earliest possible balanced separation remains open within the
remaining time intervals.
[Method and proof](../../../../successors/balanced-sensor-heat-v1/README.md)

The independent signed solver reconstructed the response of all 775
waveforms and checked 18,592 deadline classifications. The isolated
replay reproduced the exact heat and time ledgers. The result applies
to a single terminal read of the authored passive network. Real
actuator energy, physical sensor noise and parameter recovery remain
unverified.
[Independent audit](../../../../successors/balanced-sensor-heat-v1/results/audit.json) ·
[Verification](balanced-sensor-heat-verification.json)
