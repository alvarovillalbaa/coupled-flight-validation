# Unfrozen invalid-status refusal correction

The first development control run failed one of 24 tests per runtime. Mutating
a fixed-role status to IDENTIFIED was already refused by a missing-scale
KeyError, but the authored test required AssertionError. Before any complete
matrix and before the local freeze, an explicit allowed-status assertion was
added to the independent auditor. The second 24-control run passes in both
interpreters. No response, parameter, scale-selection or bound formula changed.

The [initial auditor](scale-obstruction-development-01-audit.py.txt),
[first failure](scale-obstruction-development-01.json) and
[passing successor control run](scale-obstruction-development-02.json) are
retained. The final scientific freeze was created after these controls.
This is a development correction, not a replacement of a frozen outcome.
