# AE-06 — Flight-representative validation of coupled aircraft systems

**Proposed repository:** `coupled-flight-validation`  
**Status:** Proposed validation-research platform, 2026-10-28; no flight evidence has been collected.  
**Intent source:** [eng-research, Aerospace table → Flight-representative testing and validation of coupled systems](https://app.notion.com/p/402a1ee8bd068049accae3dcf68095ae). No platform, fidelity requirement, or acceptance basis is specified in the source.

## 1. Thesis and independent product

Investigate when subsystem-level agreement fails to predict mission-level aircraft behavior, and which combinations of model fidelity, uncertainty representation, and fault scenarios produce credible integrated conclusions. The proposed default is an electric civilian aircraft with coupled propulsion, battery, thermal, flight-dynamics, sensing, and autonomy models. Other vehicle classes require separate applicability cards.

The independently useful product is a validation workbench: scenario orchestration, synchronization checks, analytic benchmark fixtures, co-simulation adapters, discrepancy analysis, and a machine-readable credibility dossier. A laboratory can use it to assess its own models without adopting the rest of the portfolio. Its commercial value would be evidence management and repeatable validation studies, not automatic certification.

Research question: does a staged, uncertainty-aware coupled validation program identify mission-critical model errors missed by nominal subsystem testing? H1: coupled perturbations reveal interactions absent in one-variable-at-a-time tests. H2: increasing simulation fidelity does not consistently improve prediction unless the added parameters are identifiable and validated. H3: a domain-specific credibility record prevents more invalid extrapolations than a single global model “accuracy” score.

## 2. Evidence terminology and scope

**Verification** asks whether the implemented equations and software behave as intended. **Calibration** estimates parameters from selected observations. **Validation** compares predictions with independent observations for a stated use. A second simulator is useful corroboration or cross-code comparison; it is not physical truth. Training a surrogate on a high-fidelity model and comparing it to the same model establishes approximation fidelity, not real-aircraft validity.

Use [NASA-STD-7009B](https://standards.nasa.gov/standard/NASA/NASA-STD-7009) as a reference for explicit model credibility and intended-use records [AER-S11]. This is a proposed methodology informed by that source, not a claim of NASA review or compliance. Requirements and acceptance thresholds must be selected for this study's decisions.

The first release supports analytic fixtures, recorded data replay when suitable public data exists, and software-in-the-loop experiments. Hardware-in-the-loop, bench rigs, pilot-in-the-loop, and flight testing are later evidence levels. If independent measurements are unavailable, the report must say “verified/cross-compared but not physically validated” for the affected claim. Delivering a clear gap analysis is an acceptable research outcome.

## 3. Coupled system and artifact contracts

The proposed co-simulation graph includes propulsion demand, electrical supply, thermal state, vehicle motion, sensor observations, state estimation, and controller commands. Every edge needs units, frame, sampling interval, delay semantics, and causality. Explicitly represent scheduler jitter, stale states, solver failures, and reset behavior. Do not use future simulator state to inform the controller.

| Artifact | Required content |
|---|---|
| Model card | Equations or implementation reference, version/hash, parameters, calibration data, intended use, validity domain, unsupported effects |
| Scenario | Initial state, environmental forcing, demanded task, fault schedule, random seeds, stop criteria, evaluation endpoints |
| Signal | Time in s with clock identity, value/unit, frame if spatial, sample/hold/interpolation policy, quality and missingness flags |
| Observation | Measurement system, calibration uncertainty, timestamp uncertainty, independent experiment identity, label provenance |
| Credibility result | Requirement/claim ID, verification evidence, validation comparison, discrepancy, uncertainty, passed/failed/indeterminate disposition, domain limits |

Store model discrepancy separately from sensor measurement error and solver error. Preserve covariance or dependency assumptions for coupled inputs. A parameter fitted to hide one discrepancy may distort another regime; log the calibration objective and excluded conditions.

Proposed scenario families are nominal mission, hot-day/high-demand, cold/degraded storage, gust/localization degradation, communication delay, and a propulsion derating event. These are study classes, not an exhaustive hazard catalogue. Each has a reason tied to an interaction, such as reduced available power changing climb trajectory and cooling flow.

## 4. Baselines, experiments, and model hierarchy

Use three model variants: independently tested but loosely coupled components; an explicitly coupled low-order model; and a selected higher-fidelity model. Keep mission requirements, perturbations, and outputs matched. Add fidelity only for a question whose uncertainty budget justifies it. A more expensive simulator with uncalibrated parameters does not automatically rank higher.

First verify mass, charge, and energy balances on analytic cases. Test time-step refinement, interface delays, frame transformations, discontinuities, and deterministic replay. Next compare independent solvers on a common low-order formulation. Finally validate selected outputs against separately identified observations, with calibration and evaluation campaigns disjoint where possible.

Use a screening design to identify dominant interactions, followed by preregistered targeted experiments. Include paired conditions that alter one subsystem and coupled cases altering two or more. For example, jointly vary thermal boundary conditions and battery resistance; compare the coupled effect with the sum of isolated effects. Preserve regime-specific effects instead of averaging them away.

Held-out validation must use independent conditions or physical units, not neighboring samples from the same calibration run. Estimate time alignment before comparing dynamics and report its uncertainty. Score trajectory tracking, energy, peak temperature, limit exceedance, completion, and failure-detection latency only where corresponding reference observations exist. Use normalized error metrics with physically meaningful scales; arbitrary normalization can hide important absolute errors.

## 5. Proposed numerical and evidence gates

Thresholds below are initial study assumptions. Freeze or replace them with justified values before final tests:

- **AE-06-R1:** Every coupling edge has a contract; incompatible units, frames, clock domains, and nonmonotonic timestamps fail before a run starts.
- **AE-06-R2:** Analytic balance fixtures agree within 0.1%. A provisional 1% change in the primary integrated endpoint under time-step refinement is a screening threshold; tighter convergence is required when the design decision is closer than that.
- **AE-06-R3:** Every model has separate calibration and validation evidence references, or an explicit “no independent validation evidence” flag. Cross-code agreement is never mislabeled physical validation.
- **AE-06-R4:** At least three nominal and three coupled-fault scenario families are reproducible. The count is a proposed coverage target, not a completeness claim.
- **AE-06-R5:** Each claim has a discrepancy distribution, uncertainty budget, intended-use domain, and disposition. An error interval overlapping the acceptance boundary yields “indeterminate” until resolved.
- **AE-06-R6:** The dossier supports the same conclusion when regenerated in a clean environment from frozen inputs. A conclusion that a model is unsuitable for a use case is a successful validation finding.

Do not use a universal accuracy percentage across temperature, energy, collision events, and structural margins. For a downstream safety-relevant decision, the allowed model error must be small relative to its decision margin and uncertainty budget. If that relationship cannot be established, the model can remain useful for exploration without being suitable for that decision.

## 6. Stage progression and physical applicability

Progress from equations and contracts to analytic verification, then software integration, then independent data comparison, then a separately scoped rig/flight program if needed. Each stage produces a dossier with unresolved discrepancies and a next-evidence recommendation. Passing a stage does not authorize the next physical test.

For a future rig, specify sensor placement, bandwidth, calibration, clock synchronization, test repeatability, and representativeness limits before collecting data. For a future flight comparison, define the operating concept, approved aircraft configuration, responsible test organization, and the subset of the mission envelope being assessed. The [EASA VTOL source set](https://www.easa.europa.eu/en/document-library/product-certification-consultations/special-condition-vtol) may inform a later applicability map [AER-S03], but this generic workbench does not grant certification credit.

## 7. Dependencies, independent use, and backlog

FND-01 `research-contracts` defines evidence envelopes. Accept optional model artifacts from AE-01 `sensing-aircraft`, AE-02 `civilian-air-taxi`, AE-03 `propulsion-architectures`, AE-05 `propulsion-durability`, AE-08 `propellant-management`, and EN-02 `storage-density`. Accept mission/decision traces from AE-04 `drone-coordination`. Publish credibility and domain-limit artifacts back to those producers; this is an evidence feedback loop, not a circular code dependency.

AI-01 `evaluation-lab` can compare scenario-selection methods; AI-04 `objectives-oversight` can study how reviewers identify unsupported validation claims; AI-02 `factuality-uncertainty` can audit the dossier's statements. FND-02 `decision-runtime` is optional for model-in-the-loop controllers, with all actions constrained by the simulation adapter.

Proposed structure: `src/cosim/`, `src/clocks/`, `adapters/`, `model_cards/`, `scenario_library/`, `reference_data/`, `verification/`, `validation/`, `credibility/`, and `thesis/`.

1. **AE-06-T1:** Define intended-use decisions, signal contracts, and evidence dispositions.
2. **AE-06-T2:** Implement analytic fixtures, clock/frame checks, and deterministic replay.
3. **AE-06-T3:** Integrate the low-order model and compare independent implementations.
4. **AE-06-T4:** Execute coupled-factor experiments and independent-data comparisons where available.
5. **AE-06-T5:** Publish credibility dossiers, failed/indeterminate claims, reusable scenarios, and a prioritized measurement plan.
