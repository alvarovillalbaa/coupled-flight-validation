# Study sources

## Study inputs

The [original specification](docs/provenance/AE-06-coupled-flight-validation.md) records the proposed scope. Use the [current research unit](docs/research/coupled-flight-validation/README.md) to distinguish proposed questions from measured outcomes.

- [00-portfolio-architecture.md](docs/provenance/00-portfolio-architecture.md)
- [01-research-method.md](docs/provenance/01-research-method.md)
- [02-interface-contracts.md](docs/provenance/02-interface-contracts.md)
- [03-execution-plan.md](docs/provenance/03-execution-plan.md)
- [README.md](docs/provenance/original-register.md)
- [zip-digests.json](docs/provenance/zip-digests.json)

## Publication evidence

The [publication review](docs/results/2026/12-14/publication.json) records the source comparison and its limits. The [portable records](docs/results/2026/12-14/portable/README.md) are derivatives for review. Keep the original inputs for replay. See the [additional provenance review](docs/results/2026/12-14/additional-review.md). See the [observed rerun records](docs/results/2026/12-14/observed-rerun/).

## Portable verification records

These entries locate review copies in the published JSON. Match the source field to the original path below. The digest identifies the original file, before machine-specific paths were replaced.

### noise-radius-verification

- Source `docs/results/2026/11-21/noise-radius-verification.json`
- [Portable record](docs/results/2026/12-14/portable/11-21.json)
- Original SHA-256 `b5bd6dce14794647f3e3d3f88e1906e791eafae60770211477891eec36f7ca65`

### scale-obstruction-verification

- Source `docs/results/2026/11-22/scale-obstruction-verification.json`
- [Portable record](docs/results/2026/12-14/portable/11-22.json)
- Original SHA-256 `614a11f9cf992926f43f2618895572eb81570db0d9a325f1cb872f889798f2f8`

### local-thermal-obstruction-verification

- Source `docs/results/2026/11-24/local-thermal-obstruction-verification.json`
- [Portable record](docs/results/2026/12-14/portable/11-24.json)
- Original SHA-256 `3c3b0592b41bbdc85b66e8cf9fcb919b5d22427cd352b93e708aa44cf4f7a9fb`

## Frozen evidence

The [replay guide](docs/runbooks/frozen-replay.md) maps the original inputs to their current locations. Historical paths and hashes in receipts refer to the [published snapshot](https://github.com/alvarovillalbaa/coupled-flight-validation/tree/271fb6a93329dd394eb2cbf0c4da3a583fcddf55).

The [v2 input map](successors/source-layout-v2/bindings.json) binds the current files to the published names. The [frozen inventory](successors/source-layout-v2/inputs.sha256) lists the expected bytes for each entry.
