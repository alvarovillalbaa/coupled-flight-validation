# Balanced heat readouts under quadratic and cubic sensor drift

Four balanced heat blocks distinguish **775 of 1,328 modeled
core-capacity pairs** under arbitrary quadratic bias. Five blocks
retain the same **775 pairs** under arbitrary cubic bias. The
latest retained witnesses finish at **29,704 s** and **37,130 s**,
respectively, compared with 22,278 s for linear drift. The
comparison uses 1 mW signed sensor power, ±10⁻⁷ K reading error,
and a 1.01% change in core capacity with the other five thermal
parameters fixed.
[Frozen method](../../../../successors/thermal-polynomial-drift-v1/README.md) ·
[Linear-drift comparison](thermal-affine-drift-findings.md)

| Deadline (s) | Three reads, linear drift | Four reads, quadratic drift | Five reads, cubic drift |
|---:|---:|---:|---:|
| 1,200 | 9 | 3 | 0 |
| 2,400 | 222 | 114 | 35 |
| 4,800 | 591 | 454 | 305 |
| 9,600 | 751 | 714 | 643 |
| 19,200 | 774 | 770 | 760 |
| 38,400 | 775 | 775 | 775 |

The equally spaced readings use finite-difference weights that
annihilate the specified polynomial. Thermal state carries across
blocks and cumulative signed sensor heat is zero at each read.
Four reads succeed without any waits in 642 cases. Five reads
succeed without any waits in 635. Testing all block polarities up
to global reversal does not advance any witness in the registered
wait grid. The largest retained between-block wait is 2,048 s
for either degree. Times are constructive upper bounds within
the tested family.
[Exact clocks, polarity bounds and curvature intervals](../../../../successors/thermal-polynomial-drift-v1/results/study.json)

The three-read witnesses keep an arbitrary offset and slope but
lose separation as curvature increases. Each hypothesis can
have its own additive bias and second-derivative bound. The
count of overlapping readings includes equality at the
critical curvature.

| Curvature allowance per hypothesis (µK/h²) | Three-read separation | Three-read overlap |
|---:|---:|---:|
| 0 | 775 | 0 |
| 0.00001296 | 771 | 4 |
| 0.0001296 | 768 | 7 |
| 0.001296 | 748 | 27 |
| 0.01296 | 686 | 89 |
| 0.1296 | 476 | 299 |
| 1.296 | 85 | 690 |

The inherited all-duration obstruction excludes the remaining
553 pairs at ±10⁻⁷ K and all 1,328 at ±10⁻⁴ K. The independent
solver checked 4,100 wait probes, 49,504 polarity bounds, 3,100
full histories across both polarity arms and 775 archived curvature controls.
The Gitless export replayed the capture byte for byte. The
native unit, analytic, pilot/main, interchange and isolated
replay checks also passed.
[Verification](thermal-polynomial-drift-verification.json)

The model uses authored thermal parameters, known signed heat
and controlled polynomial bias. Measured instrument drift,
bidirectional heat actuation and simultaneous parameter
changes remain open.

## Reproduce the verification

```sh
python3.12 -B tools/verify_polynomial_drift_export.py \
  --freeze-sha256 5d59091d5fba1d65c009f379287c2b5968dd502e32ea2d230d265d642eb4cda4 \
  --study-sha256 3cdcdbea6fc09c1303d7407b843c15d39a4b3b0c6f7818cbbd1083466ad1c7b9 \
  --replay-python python3.11 --audit-python python3.12
```
