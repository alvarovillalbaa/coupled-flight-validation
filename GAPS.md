# Evidence limits

Passing fixture checks alone cannot validate a physical aircraft.

## Frozen replay

[experiments/main-freeze.json](experiments/main-freeze.json) and [tools/verify_public_replay.py](tools/verify_public_replay.py) record or read historical paths. Follow the [replay guide](docs/runbooks/frozen-replay.md) for those checks. File identity alone does not establish a successful numerical rerun. Missing or restricted inputs remain subject to the [original evidence limits](SOURCES.md).

[Source layout v2](successors/source-layout-v2/README.md) tests recovery of the published files. Its scope excludes unpublished originals, new scientific outcomes and changes to prior acceptance thresholds.
