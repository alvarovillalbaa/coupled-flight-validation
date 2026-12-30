# Export verification

For historical exports, [stage the publication](../docs/runbooks/frozen-replay.md) first. Use the portable launcher in that export.
Pass the original command's script name and arguments to the launcher. Each
verifier keeps its original source bytes, input pins and replay checks.

```sh
python3.12 -B tools/run_portable_export.py verify_command_delay_export.py --help
```

The system temporary directory is the default stage location. To use another
location, pass `--stage-root` before the script name. Choose a writable directory
outside the workspace on the same filesystem as the repository and every
input. This lets the original verifier stage files with hard links and remove
the temporary tree when it finishes. External inputs still need to match their
published pins.

## Public research replay

Run the public verifier from a clean checkout with Python 3. It resolves the historical path names through the [replay guide](../docs/runbooks/frozen-replay.md) mapping. It verifies the original thesis and its source files at the locations bound by the v2 inventory. It checks the
[versioned dependency manifest](../docs/results/2026/12-14/replay-dependencies-v1.json),
all 12 archived study bindings, and the published path-redacted records.

```sh
python3 -B tools/verify_public_replay.py
python3 -B tools/verify_public_replay.py --replay dual-heating-v1
python3 -B tools/verify_public_replay.py --replay sensor-lag-identifiability-v1
python3 -B tools/verify_public_replay.py --replay excitation-obstruction-v1
python3 -B tools/verify_public_replay.py --audit-sensor-lag
```

The replay commands compare regenerated numerical study JSON with the archived
bytes. The sensor-lag audit runs separately from the primary model. These
checks cover synthetic studies and confer no physical validation or operating
authority.

Every redacted record has a publication receipt for its original SHA-256 and a
separate pin for the published projection group. The public verifier checks
the available projection against that group pin and checks that the historical
binding names the recorded original digest. An authorized holder of the
originals can also check those bytes with `--originals /path/to/authorized/archive`.
The unchanged historical commands that read original owner metadata still
require those exact bytes.
