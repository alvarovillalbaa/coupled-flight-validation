# Earliest core-capacity separation with zero net sensor heat

At a 1 mW signed sensor-port peak and a deterministic error of 10⁻⁷ K per
reading, the model gives a one-second first-time bracket for all 775
separable pairs. The earliest threshold is enclosed by 287 and 288 s.
The last threshold is enclosed by 7,425 and 7,426 s. Each lower endpoint
rules out separation by every admissible waveform. Each upper endpoint
comes with a separating waveform of exactly zero signed port heat. The
remaining 553 pairs cannot separate at any duration. At 10⁻⁴ K, all 1,328
pairs remain ambiguous at any duration.

| Deadline (s) | Separations previously certified | Separations now certified | Excluded by the deadline |
|---:|---:|---:|---:|
| 300 | 0 | 3 | 1,325 |
| 600 | 9 | 128 | 1,200 |
| 1,200 | 295 | 505 | 823 |
| 2,400 | 617 | 719 | 609 |
| 4,800 | 688 | 770 | 558 |
| 9,600 | 762 | 775 | 553 |
| 19,200 | 775 | 775 | 553 |

No pair remains indeterminate at these deadlines. The previous construction
balanced a waveform by prepending an opposite pulse and sometimes a wait.
The new certificates use the optimum over balanced inputs. At each upper
endpoint the waveform spends half its duration at +1 mW and half at −1 mW.
For 734 pairs the selected interval lies in the interior of the experiment.
The other 41 use a half-duration hold at each sign with one switch.

Across the 775 pairs, the median additional time caused by the zero-net
constraint is enclosed by 354 and 356 s. This comparison uses the earlier
one-second unrestricted brackets for the same pairs. For the latest balanced
pair, card 1193, the unrestricted threshold lies between 4,376 and 4,377 s.
The extra time lies between 3,048 and 3,050 s. The median improvement over the
previous constructive balanced upper bounds is 346 s using the new certified
upper endpoints.

The proof uses the single maximum and minimum of the impulse gap. It converts
the optimum over all balanced waveforms into a single interval of length
half the read horizon. Directed impulse signs locate the maximizing interval,
and a curvature bound encloses its gain. The signed Taylor implementation
independently verified 775 lower exclusions and 775 upper separations,
including every chronological heat ledger.
[Method](../../../../successors/balanced-heat-timing-v1/README.md) ·
[Per-pair certificates](../../../../successors/balanced-heat-timing-v1/results/study.json) ·
[Verification](balanced-heat-timing-verification.json)

The bounds apply to a single terminal reading from the modeled sensor and
the registered 1.01% changes in core heat capacity. Measuring an actual sensor
at either error budget, delivering symmetric heating and cooling, and
estimating multiple parameters jointly remain open.

From the owner repository:

```sh
python3.11 -B successors/balanced-heat-timing-v1/run_timing.py replay \
  --freeze-sha256 b47bb7255e8e3630e66d8f1c42ea67adfd75c2250cbe1af7d974e9652673158d \
  --study-sha256 2081c09ae533efbd9e6c842c5dbea608c290ec5f111a2e83e7ba07ce6302269d
python3.12 -B successors/balanced-heat-timing-v1/audit_timing.py \
  --freeze-sha256 b47bb7255e8e3630e66d8f1c42ea67adfd75c2250cbe1af7d974e9652673158d \
  --study-sha256 2081c09ae533efbd9e6c842c5dbea608c290ec5f111a2e83e7ba07ce6302269d
```
