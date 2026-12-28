# Public source replay verification

The [public replay verifier](../../../../tools/README.md) checked all 12 study
bindings, including 454 distinct exact public owner files and 87 distinct
owner files represented by path-redacted records. The versioned manifest
checks all 105 published projections in seven groups. An authorized local
archive matched the exact original SHA-256 for all 87 projected bound files.

A Gitless source export with network access denied reproduced these archived
study files byte for byte.

- `dual-heating-v1` study JSON
- `sensor-lag-identifiability-v1` study JSON and independent audit JSON
- `excitation-obstruction-v1` study JSON covering all 1,328 source cards

Six negative controls rejected a changed digest, a path alias, a path outside
the source root, duplicate JSON keys, a nonfinite value, and an incomplete
projection group.

In a separate network-denied workspace, the exact authorized owner files
allowed the unchanged dual-heating analysis and independent audit, sensor-lag
negative checks, and excitation-obstruction study and independent audit to
run. The excitation-obstruction unit suite passed eight tests. The original
records and frozen files retain their existing publication status and digests.

These are synthetic numerical and source-integrity checks. They confer no
physical validation, qualification or operating authority.
