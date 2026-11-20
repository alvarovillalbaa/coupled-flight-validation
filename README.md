# coupled-flight-validation

<!-- project-family:start -->
> **Project family:** [Engineering Research](https://github.com/alvarovillalbaa#engineering-research) · **Area:** Aerospace
<!-- project-family:end -->

Last updated: 2026-11-05

AE-06 v0.1.0 is an offline validation workbench for an authored electric
aircraft proxy. It verifies equations, compares coupled models, diagnoses
interaction errors and emits claim-level credibility dossiers. **Verified /
cross-compared but not physically validated.** No aircraft observations were
available in the supplied source package; the measurement plan remains explicit.

Python 3.11+ standard library; no install, server or credentials needed:

```sh
PYTHONPATH=src python3.12 -m coupled_flight simulate --scenario examples/scenario.json --model model_cards/electric-vertical-v1.json --graph examples/graph.json
PYTHONPATH=src python3.12 -m coupled_flight compare --prediction examples/prediction.json --observation examples/observation.json --allowed-error-m 0.3
```

The second command demonstrates synchronization and uncertainty with an authored
linear fixture. It supplies no physical evidence. All CLI inputs are local files;
bad contracts exit 2. Python APIs are `simulate`, `import_artifact`,
`compare_observations` and `assess_use` in `src/coupled_flight/`.

Read [model and signal semantics](docs/references/model.md), the
[frozen main protocol](experiments/main-protocol.json),
[acceptance evidence](docs/references/acceptance.md),
[thesis](reports/thesis.md), [measurement plan](validation/measurement-plan.md),
and [release status](docs/release-status.json). Full run ledgers retain all
attempts; reports preserve failed and indeterminate comparisons.

Reproduce from this source tree:

```sh
PYTHONPATH=src python3.12 -m unittest discover -s tests/unit
PYTHONPATH=src python3.12 scripts/study.py replay pilot
PYTHONPATH=src python3.12 scripts/study.py replay main
PYTHONPATH=src python3.12 scripts/analyze.py pilot --check
PYTHONPATH=src python3.12 scripts/analyze.py main --check
PYTHONPATH=src python3.12 scripts/export.py --check
PYTHONPATH=src python3.12 scripts/verify.py
PYTHONPATH=src python3.12 scripts/source_export.py
git diff --check
```

Optional full FND-01 schema/bundle validation uses an existing compatible
environment and the separately supplied `research-contracts` source checkout:

```sh
PYTHONPATH=src EXISTING_PYTHON scripts/check_contracts.py --contracts-repo ../research-contracts
```

Replace `EXISTING_PYTHON` with a Python interpreter that already has FND-01's
locked validation dependencies. The workbench runtime and replay do not import
that package. No dependency installation was performed for this release.

New studies use `study.py prepare STAGE`, then commit their inputs/source,
`freeze STAGE`, `run STAGE` and `analyze.py STAGE`. The shipped pilot/main files
are immutable; corrections require new protocol versions and preserved ledgers.
Only this bounded spec is implemented. Optional sibling producers hand off
versioned files; no sibling package or service is required.

No redistribution license is assigned. Authored fixtures permit private
research/replay; external rights remain with their sources. There is no hosted
service, hardware integration, flight control or certification credit.
