# Uniform positive-noise thermal inverse

Last updated: 2026-11-21

Status: **numerical study, independent audit, both complete runtime replays and
artifact/readback checks pass**. The
[verification receipt](../../docs/results/2026/11-21/noise-radius-verification.json)
records the numerical checks and preservation boundary. Physical validation
and source export/fresh installation remain open.
The authoritative serial [study](results/study.json) and [audit](results/audit.json)
retain 1,328 positive uniform radii after 19,866 trials, with zero radius-cap refusals.
The sufficient radii range from approximately 4.93e-39 to 1.73e-25 K. Both 1,328-card
fixed comparisons at 1e-7 and 1e-4 K remain numerically unresolved. All 3,984 accepted
root families are wider than the old point-sized refinement target.
The [findings](../../docs/results/2026/11-21/noise-radius-findings.md)
link the complete tables and current proof limits.

Read the [frozen protocol](protocol.json), [derivation](reference.md) and
[freeze](freeze.json). The new blind inverse uses verified preconditioned
linear systems and sign-separated root families. It seeks positive readout
error radii whose doubled boxes give a 1% relative parameter-diameter bound
for every compatible positive chain in the declared topology. This is a
conditional model certificate, not a calibrated sensor specification or a
claim of maximal noise tolerance. Every old source box, inverse refusal,
alias role and native outcome remains unchanged.

The 19 T1/T2 controls pass on Python 3.11 and 3.12. All nine native verification
commands also pass. Two invented controls per runtime first checked spawned
worker equivalence. Each full replay then recomputed all 1,328 cards and 19,866
search trials using the unchanged frozen functions. The complete canonical
tape, report and independent audit match the serial capture on both runtimes.
Workers are ordinary local numerical processes, with no model/provider calls
or separate AI agents.

The [workspace execution note](../../../docs/results/2026/11-21/noise-radius-live-run.md)
records the completed sessions and verification order. Preserve first results
and historical observations. The replay driver cannot write scientific
results; it changes scheduling only. The independent auditor remains a
separate phase, and the first serial capture remains authoritative.

Physical heat/readout/clock gains, initialization, installed topology, extra
modes, finite heater bandwidth and physical validation remain open. Source
export/fresh installation remains storage-gated. No publication, hardware
operation, downstream admission or recovered-laptop merge is authorized here.
