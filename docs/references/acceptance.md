# AE-06 acceptance and completion audit

Last updated: 2026-11-05

Authoritative scope: the archived AE-06 spec, tasks T1–T5 and research gates
G0–G5. The spec expressly allows a gap analysis when independent observations
are unavailable. Physical/flight work is a later separately scoped extension.

| Requirement | Current evidence and disposition |
|---|---|
| T1: intended decisions, signals, dispositions | model card, model reference, graph.json, evidence.py, frozen protocol; implemented |
| T2: analytic fixtures, clocks/frames, replay | 15 T2 tests, analytic.json, deterministic source replay; implemented |
| T3: low-order integration, independent implementation | production Euler/RK4 RHS versus independently coded common-formulation Heun RHS, per-scenario reference outputs; implemented |
| T4: screening/targeted coupled factors; independent data where available | matched 2×2 design in 7 families, full 672-run ledger, separate sync/evaluation observation adapter; independent physical data unavailable and explicitly indeterminate |
| T5: dossiers, reusable scenarios, failed/indeterminate claims, measurements | 63 claim records, thesis, domain-use gate, FND-01 dossiers and measurement-plan.md; implemented |
| R1: edge compatibility / chronology | ten declared edges, strict graph/scenario/signal validators; unit/frame/clock/timestamp rejections in tests; implemented |
| R2: <=0.1% analytic and 1% refinement screen | worst analytic 1.89e-15 relative; worst main primary energy refinement 0.01909%; passed software screen |
| R3: separate evidence / no physical mislabel | model card empty calibration/validation arrays plus explicit absence flag, every claim cross-code label, physical disposition indeterminate; implemented |
| R4: 3 nominal + 3 coupled-fault families | 3 nominal and 4 coupled-fault families across disjoint pilot/main inputs; reproducible |
| R5: discrepancy, budget, domain, boundary overlap | complete per-family distributions, absolute thresholds and conservative dependency-aware envelopes; 30 passed / 6 failed / 27 indeterminate; physical error unbounded |
| R6: regenerated conclusion from frozen inputs | gitless network-denied export replays pilot/main and byte-checks reports/envelopes; exact main replay also under Python 3.11; existing runtime, no fresh install claim |
| Common method: freeze/splits/denominators/resources | digest freezes, worlds 0 vs 1..8, attempted=valid+failed and scheduled=attempted+unattempted assertions; complete execution timing; 0 provider calls / EUR spend |
| Common method: artifacts/report/rights/limitations | FND-01 dataset/experiment/result/artifact records, typed hash-confined handoffs, 3 tamper rejections, thesis and rights metadata; implemented |

Claim thresholds and reference comparisons are synthetic exploration decisions.
No downstream safety-relevant decision margin has been established. The 1%
energy gate cannot support a closer decision. No universal model accuracy
percentage, human-study effectiveness or physical reliability rate is reported.

G0 scope, G1 authored evidence/baselines, G2 pilot, G3 freeze, G4 scheduled
study and G5 computational release are evidenced. Human research review is
deferred by user instruction. G6 and all empirical/physical qualification are
separate future work. Publication state is maintained in release-status.json
and publication.json; this audit does not imply a merge before its receipt.
