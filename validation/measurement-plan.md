# Prioritized independent measurement plan

Last updated: 2026-11-05

Current disposition for physical prediction: **indeterminate — no independent
validation evidence**. The supplied archive has methodology, no suitable
licensed synchronized aircraft observations. No data acquisition is asserted.

1. **Electrical/thermal bench, separately scoped:** identify a real battery,
   motor and operating range, rights and responsible laboratory. Measure pack
   voltage/current and input/shaft power with calibrated uncertainty, core and
   surface temperatures with stated placement/bandwidth, ambient temperature
   and cooling airflow. Log independent unit IDs, clock calibration, repeatability
   and censored stops. This addresses the largest unbounded model discrepancy;
   it is not authorized or performed by this software release.
2. **Calibration and validation campaigns:** fit resistance, thermal capacity,
   heat transfer and core/surface conductance on designated units/regimes only.
   Publish objective, identifiability/covariance and excluded regimes. Hold out
   complete physical units and hot/high-demand/cold/degraded conditions. Do not
   split neighboring time samples as independent evidence.
3. **Synchronization campaign:** estimate offsets using an independent timing
   stimulus; retain offset uncertainty, timestamp jitter, dropped samples and
   interpolation support. Current importer supports scalar altitude in ENU;
   additional channels need explicit versioned observation contracts.
4. **Integrated rig/SIL bridge:** preserve measured boundary conditions and
   compare energy, peak temperature, tracking and detection latency only for
   outputs with corresponding calibrated reference observations. Set allowed
   discrepancies relative to the intended decision margin before evaluation.
   Refine timesteps below the decision margin; the 1% screen is insufficient
   for a closer decision. Report solver, sensor, alignment and model errors
   separately, including dependency assumptions.
5. **Later flight applicability:** define aircraft configuration, operating
   concept, approvals and responsible organization before planning any flight.
   The vertical proxy omits lateral aerodynamics and cannot qualify that stage.

Human review effectiveness (H3) also remains unmeasured. A future blinded study
needs qualified reviewers, rubric, independent labels, uncertainty, burden and
governance. The executable domain gate here verifies software behavior only.
