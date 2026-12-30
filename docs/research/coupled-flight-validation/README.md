# Transfer from components to missions

## Questions and order

1. Where do subsystem predictions agree with their reference fixtures?
2. Does that agreement survive a coupled mission replay?

## Hypotheses

Working interpretation of the [study scope](../../../docs/provenance/AE-06-coupled-flight-validation.md). Coupling can expose discrepancies that isolated checks miss.

## Reasoning

Mass and timing assumptions are shared across subsystem boundaries.

## Method

Compare paired fixtures with coupled replay under the same assumptions and retain synchronization failures. Use the [recorded method or acceptance criteria](../../../docs/references/acceptance.md). This outline leaves the original protocols and thresholds unchanged.

## Evidence and status

See the [study record](../../../README.md) and [supporting references](../../../REFERENCES.md) for existing results. Passing fixture checks alone cannot validate a physical aircraft. The next review should check the first question against the recorded assumptions before extending the comparison.

## Reproducibility

[Source layout v2](../../../successors/source-layout-v2/README.md) tests whether the publication can be recovered from this checkout. See the [replay procedure](../../runbooks/frozen-replay.md) before running historical commands.
