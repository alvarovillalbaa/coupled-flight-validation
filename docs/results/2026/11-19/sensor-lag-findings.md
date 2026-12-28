# Finite sensor response can hide different thermal systems

Version: `ae06/sensor-lag-identifiability/1.0.0`.

Adding an unknown, nonloading first-order readout lag to the fixed 60/40 thermal
topology can increase the twofold surface inverse ambiguity to six parameter
triples. This is an exact model statement: different capacity, conductance and
sensor time constant can give the same noise-free readout for every prescribed
heat input from zero initial state. The [derivation](../../../../successors/sensor-lag-identifiability-v1/reference.md)
enumerates all possible sensor-pole assignments and both capacity roots.

The [protocol](../../../../successors/sensor-lag-identifiability-v1/protocol.json)
and [local freeze](../../../../successors/sensor-lag-identifiability-v1/freeze.json)
precede the first calculation. All three transfer functions are authored
mathematical fixtures with known 5 W/K convection. They are not sensor records,
thermal measurements, fitted parameters or new physical confirmation.

| Authored pole rates, 1/s | Distinct compatible triples | Negative inverse slots | Duplicate inverse slots | Candidates after exact independent tau knowledge |
| --- | ---: | ---: | ---: | --- |
| 0.001, 0.01, 0.1 | 6 | 0 | 0 | 2 at each of 10, 100 or 1000 s |
| 0.001, 0.002, 0.02 | 4 | 2 | 0 | 2 at each of 500 or 1000 s |
| 0.001, 0.001, 0.01 | 2 | 2 | 2 | 2 at 1000 s |

All 18 scheduled inverse slots remain in the [candidate CSV](sensor-lag-candidates.csv):
14 are compatible, including two explicit duplicate references, and four have
negative discriminants. The repeated-pole case preserves pole multiplicity
without promoting duplicate assignments into new physical alternatives.
Exact independent knowledge of tau removes the pole-permutation ambiguity but
leaves two thermal candidates in every compatible tau group here.

For a 100 W step over 120 seconds, the separated-pole example gives:

| Tau, s | Capacity, J/K | Conductance, W/K | Core rise, K | True surface rise, K | Measured readout rise, K |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1000 | 160.435608 | 1.235500 | 70.635233 | 13.306809 | 0.835262 |
| 1000 | 389.564392 | 7.284500 | 23.872197 | 13.306809 | 0.835262 |
| 100 | 126.953920 | 0.077363 | 148.430874 | 2.082417 | 0.835262 |
| 100 | 4923.046080 | 116.334637 | 2.475210 | 2.082417 | 0.835262 |
| 10 | 1604.356076 | 1.235500 | 11.605785 | 0.959977 | 0.835262 |
| 10 | 3895.643924 | 7.284500 | 4.403231 | 0.959977 | 0.835262 |

These rounded values are [descriptive model readbacks](sensor-lag-step-example.csv),
not physical temperature predictions or instrument coverage. In particular,
the large core rises do not validate constant material coefficients or the
assumed absence of temperature-dependent electrical feedback. The sensor is
nonloading by construction and adds no term to the heat ledger.

The [independent audit](../../../../successors/sensor-lag-identifiability-v1/results/audit.json)
checks 14 positive inverse certificates and their exact forward polynomial
identities. The 12 distinct triples undergo all three heat probes at three
resolutions: 108 solves. A separately coded Decimal100 transfer-function
convolution checks 4,212 temperature values and 216 energy values, including
the repeated-pole formula. Maximum fine-grid temperature error is about
5.04e-10 K; maximum fine-grid energy relative error is about 5.77e-14.
Fine readouts across equal-transfer alternatives differ by at most 5.69e-14 K.
The exact identities, rather than these sampled differences, establish the
conditional all-input equivalence. The audit imports neither primary module.

The [verification receipt](sensor-lag-verification.json) records 21 authored
controls per Python 3.11/3.12 runtime, four exact phase replays, 12 rejected
complete-report corruptions, FND-01 byte/metadata checks and native regression
and replay evidence. A pre-freeze evidence-directory preparation error is
preserved separately; no scientific first result was replaced. The root and
owner preserve all prior protocols, outcomes, failed studies and dirty work.

As context, [Augustin and Fröhlich (2019)](https://pmc.ncbi.nlm.nih.gov/articles/PMC6566318/)
describe first-order sensor approximations and dependence of real response on
construction and operating conditions. No experimental values from that paper
enter these examples. No new general identification theorem is claimed.

Real sensor loading, multiple response modes, unknown heat or initial states,
time-varying cooling and measurement noise require different inverse models.
Actual sensor/heat/core/surface campaigns and held-out physical units remain
unavailable. Source export and fresh installation were not executed because
Storage Guard remains below its reserve. No aircraft qualification, physical
calibration, hardware control or operating authority follows.

The next useful measurement-design step is to test independently characterized
sensor dynamics alongside an additional informative channel or cooling
condition, carrying its uncertainty rather than treating a fitted time constant
as a known material property.
