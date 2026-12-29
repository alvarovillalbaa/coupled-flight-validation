# Replay frozen studies

Use the [current source register](../../SOURCES.md) for new work. A frozen verifier may also check old documentation paths, instructions or report hashes. The [pre-migration revision](https://github.com/alvarovillalbaa/coupled-flight-validation/tree/271fb6a93329dd394eb2cbf0c4da3a583fcddf55) preserves those names and bytes together. The original source references in JSON are relative to that revision.

## Current checkout

Keep the 8 files below byte-identical at their registered paths. For example, [this study record](../../experiments/main-freeze.json) pins [docs/sources/zip-digests.json](../../docs/sources/zip-digests.json). Only [SOURCES.md](../../SOURCES.md) tracks new sources. Treat the paths below as study inputs. A change to a bound file requires a separately versioned study.

- [docs/sources/00-portfolio-architecture.md](../../docs/sources/00-portfolio-architecture.md)
- [docs/sources/01-research-method.md](../../docs/sources/01-research-method.md)
- [docs/sources/02-interface-contracts.md](../../docs/sources/02-interface-contracts.md)
- [docs/sources/03-execution-plan.md](../../docs/sources/03-execution-plan.md)
- [docs/sources/AE-06-coupled-flight-validation.md](../../docs/sources/AE-06-coupled-flight-validation.md)
- [docs/sources/README.md](../../docs/sources/README.md)
- [docs/sources/zip-digests.json](../../docs/sources/zip-digests.json)
- [reports/thesis.md](../../reports/thesis.md)

The archive is useful for comparisons with the original publication. It cannot supply any owner files that were omitted from publication.

## Export the historical layout

From a clone containing the revision below, run this in a shell with pipeline error checking. Use a fresh directory with room for the export. For a shallow clone, fetch the revision first or use the [matching source archive](https://github.com/alvarovillalbaa/coupled-flight-validation/archive/271fb6a93329dd394eb2cbf0c4da3a583fcddf55.tar.gz).

~~~sh
set -eo pipefail
revision=271fb6a93329dd394eb2cbf0c4da3a583fcddf55
test "$(git rev-parse "$revision^{tree}")" = "58fa616ac000f97a2b46f12af401407dd7498bc9"
stage=$(mktemp -d)
git archive --format=tar --prefix=coupled-flight-validation/ "$revision" | tar -xf - -C "$stage"
cd "$stage/coupled-flight-validation"
~~~

Use the [commands at that revision](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/README.md) inside the export. For commands requiring Git history, use a separate clone at the same revision. Supply only authorized sibling inputs at the revisions specified by the study. A published derivative cannot replace a required original. Stop on any missing input or digest mismatch. Keep new output separate from the archived receipts.

## Original verification

The original verifier reads the published source paths directly. Run it from inside the isolated export above. Use Python 3.12 with the standard library.

~~~sh
PYTHONPATH=src:. python3.12 -B scripts/verify.py
~~~

## Input locations

Each row identifies the original path, the current file and its SHA-256. The full Git archive was checked against all 693 tracked entries in the revision. The check covers the published tree only.

| Original | Current | SHA-256 |
| --- | --- | --- |
| [docs/research/2026/2026-12-14/replay-dependencies-v1.json](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/research/2026/2026-12-14/replay-dependencies-v1.json) | [docs/results/2026/12-14/replay-dependencies-v1.json](../../docs/results/2026/12-14/replay-dependencies-v1.json) | 37b3f9844e380f3446e33e30e8248484d90d39dbdab9606649320ae3b148564b |
| [docs/sources/00-portfolio-architecture.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/00-portfolio-architecture.md) | [docs/sources/00-portfolio-architecture.md](../../docs/sources/00-portfolio-architecture.md) | 3c79b0a4d580bace246c7db63966c065fb0a7d6c00088673fd5c8b7f83bfe9d8 |
| [docs/sources/01-research-method.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/01-research-method.md) | [docs/sources/01-research-method.md](../../docs/sources/01-research-method.md) | 4b81599ed7548e9200e8efd3319737c00a8a6ad8f9478b28cfb0787c1cd59d8e |
| [docs/sources/02-interface-contracts.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/02-interface-contracts.md) | [docs/sources/02-interface-contracts.md](../../docs/sources/02-interface-contracts.md) | 0f63455ea2dc622dcb3ea37f90b3dc419acb79120f09c9a920577dc908d68499 |
| [docs/sources/03-execution-plan.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/03-execution-plan.md) | [docs/sources/03-execution-plan.md](../../docs/sources/03-execution-plan.md) | 53847ec5dfab0ce285f18b45ec6d4ddf0dfa150ff4a448a9abf910d7a1d08945 |
| [docs/sources/AE-06-coupled-flight-validation.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/AE-06-coupled-flight-validation.md) | [docs/sources/AE-06-coupled-flight-validation.md](../../docs/sources/AE-06-coupled-flight-validation.md) | 3043c955baaf65ab07205bfe51093cb68a7d13df403cb16b6a6e28b0502f9735 |
| [docs/sources/README.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/README.md) | [docs/sources/README.md](../../docs/sources/README.md) | b009f7344175d6a2ef1f7e3fda57365d20484c790b004d6128cc5096f858eb41 |
| [docs/sources/zip-digests.json](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/docs/sources/zip-digests.json) | [docs/sources/zip-digests.json](../../docs/sources/zip-digests.json) | 38cec232d6fbaae4d39232f038c725f8494f0aa3bb70bd2fa6393a0a31b97601 |
| [reports/thesis.md](https://github.com/alvarovillalbaa/coupled-flight-validation/blob/271fb6a93329dd394eb2cbf0c4da3a583fcddf55/reports/thesis.md) | [Original report bytes](../../reports/thesis.md) | b7413eb968c07fbcce2adbfedae0bc3c2d0040cf66894057829d053a528ed27f |

For the public projection checks in a current checkout, follow the [current replay commands](../../tools/README.md#public-research-replay). The public verifier reads the relocated publication records and checks the [original report](../../reports/thesis.md) directly.
