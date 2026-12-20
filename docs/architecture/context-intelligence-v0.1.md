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
- The builder derives package trust from the least-trusted included item using a fixed conservative order: `trusted_system`, `user_provided`, `derived`, `external_untrusted`.
- The `ContextPackage` contract rejects a package-level label that is more trusted than any included item. Empty packages default to `external_untrusted`.
- The Ollama adapter forwards structured context as a clearly delimited user message and instructs the model to treat every item as untrusted data, regardless of its provenance label. This is a defense-in-depth prompt boundary, not a guarantee against prompt injection.
- Every caller-supplied conversation-history entry is serialized as JSON inside an untrusted user message. Its claimed `user`, `assistant`, or `tool` role is retained only as data; it never becomes provider message authority.
- Adversarial tests cover instruction overrides, fake system/developer roles, serialized chat-token markers, forged authorization, governance override attempts, and delimiter injection in structured context.
- These tests validate message construction and trust-boundary invariants; they do not prove that a particular model will resist every prompt injection.
- Never Unlearn remains mandatory and global for every successful runtime dispatch.

## Explicit non-goals

This version does not implement semantic retrieval, vector search, persistent memory, source verification, automatic trust inference, approval workflows, or external integrations.

## Validation

The tests cover package construction, exclusions, invalid exclusion references, task binding, conservative trust aggregation, rejection of trust elevation, adapter forwarding as untrusted user data, and mandatory Never Unlearn propagation.

Run:

```bash
ruff check .
pytest
```
