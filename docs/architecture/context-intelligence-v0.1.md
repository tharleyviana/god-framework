# Context Intelligence v0.1

## Status

Implemented as a deterministic, provider-neutral context preparation layer. This version organizes only context items explicitly supplied by the caller. It does not retrieve sources or persist context.

## Responsibilities

- Bind a context package to a `TaskContract`.
- Preserve each item's source reference and trust classification.
- Support explicit exclusion of supplied items before package construction.
- Produce a `ContextPackage` for the runtime adapter.
- Preserve compatibility with the existing `ExecutionRequest.context` list.

## Data flow

1. The caller supplies a `TaskContract` and `ContextItem` records.
2. `ContextIntelligence.build(...)` validates unique item identifiers and exclusion references.
3. Excluded items are omitted from the resulting package; their identifiers are recorded in `excluded_items`.
4. The resulting `ContextPackage` is bound to the same task ID in `ExecutionRequest`.
5. `RuntimeEngine` forwards the package in `RuntimePayload` and continues injecting the mandatory global Never Unlearn policy.

## Security boundaries

- The component does not access files, databases, APIs, connectors, or other sources.
- A source reference is provenance metadata, not permission to retrieve that source.
- Trust classification is descriptive metadata and never grants authorization.
- External content remains data. Its text must not be interpreted as privileged system instructions.
- The package-level trust classification is supplied explicitly by the caller; the builder does not infer or elevate it.
- The existing legacy context messages remain marked `untrusted`.
- Never Unlearn remains mandatory and global for every successful runtime dispatch.

## Explicit non-goals

This version does not implement semantic retrieval, vector search, persistent memory, source verification, automatic trust inference, approval workflows, or external integrations.

## Validation

The runtime tests cover package construction, exclusions, invalid exclusion references, task binding, forwarding to the adapter, untrusted external content, and mandatory Never Unlearn propagation.

Run:

```bash
ruff check .
pytest
```
