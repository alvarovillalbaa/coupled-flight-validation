# Replay frozen studies

## Current checkout

From the repository root, use Python 3.11 or later with the standard library. The [v2 study](../../successors/source-layout-v2/README.md) checks the full published inventory. The stage command verifies it again while writing a new directory. No Git history, credentials or network access are needed for this step.

~~~sh
python3 -B successors/source-layout-v2/study.py replay
python3 -B successors/source-layout-v2/test_controls.py
work=$(mktemp -d)
python3 -B successors/source-layout-v2/study.py stage "$work/coupled-flight-validation" && cd "$work/coupled-flight-validation"
~~~

Use the [original commands](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/README.md) inside the export. Stop on any error. Keep outputs separate from archived results. A frozen command that reads Git history needs a separate clone at [the original revision](https://github.com/alvarovillalbaa/coupled-flight-validation/tree/271fb6a93329dd394eb2cbf0c4da3a583fcddf55) with tree `58fa616ac000f97a2b46f12af401407dd7498bc9`. Supply any authorized sibling repositories or original owner records at their specified revisions. A public projection cannot replace an original.

## Bound inputs

The [complete mapping](../../successors/source-layout-v2/bindings.json) also covers earlier publication moves and exact snapshots of edited files. Each row below opens the original and the corresponding input in this revision. Update the [live source register](../../SOURCES.md) separately.

| Published name | Current input |
| --- | --- |
| [docs/sources/00-portfolio-architecture.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/00-portfolio-architecture.md) | [docs/provenance/00-portfolio-architecture.md](../../docs/provenance/00-portfolio-architecture.md) |
| [docs/sources/01-research-method.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/01-research-method.md) | [docs/provenance/01-research-method.md](../../docs/provenance/01-research-method.md) |
| [docs/sources/02-interface-contracts.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/02-interface-contracts.md) | [docs/provenance/02-interface-contracts.md](../../docs/provenance/02-interface-contracts.md) |
| [docs/sources/03-execution-plan.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/03-execution-plan.md) | [docs/provenance/03-execution-plan.md](../../docs/provenance/03-execution-plan.md) |
| [docs/sources/AE-06-coupled-flight-validation.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/AE-06-coupled-flight-validation.md) | [docs/provenance/AE-06-coupled-flight-validation.md](../../docs/provenance/AE-06-coupled-flight-validation.md) |
| [docs/sources/README.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/README.md) | [docs/provenance/original-register.md](../../docs/provenance/original-register.md) |
| [docs/sources/zip-digests.json](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/zip-digests.json) | [docs/provenance/zip-digests.json](../../docs/provenance/zip-digests.json) |
| [reports/thesis.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/reports/thesis.md) | [successors/source-layout-v2/originals/reports/thesis.md.snapshot](../../successors/source-layout-v2/originals/reports/thesis.md.snapshot) |
