# Foundation Contracts v0.1

## Status

The Foundation Contracts package is an initial, provider-neutral data-model layer. It does not yet orchestrate context retrieval, verify evidence, evaluate generated outputs, persist memory, or gate runtime actions.

## Package

`src/god_framework/contracts/` contains:

- `TaskContract`: objective, intended outputs, constraints, source requirements, and completion criteria.
- `ContextItem` and `ContextPackage`: task-scoped context with explicit source references and trust classification.
- `EvidenceRecord`: a claim, source reference, optional excerpt/version, and assessment status.
- `CriterionResult` and `EvaluationReport`: criterion-level results and an overall evaluation status.
- `ApprovalRequest`: an action-digest-bound approval record with explicit state transitions.

All models reject unknown fields and are immutable after creation. Lists with uniqueness requirements reject duplicates.

## Trust and permission boundary

Context classification describes the provenance/trust of supplied context. It does not authorize access to a source or permit retrieval. Authorization must be checked independently before any source is accessed.

The context classifications are:

- `user_provided`
- `trusted_system`
- `external_untrusted`
- `derived`

## Evidence semantics

An evidence record requires a source reference. The `verified` status must only be assigned after an actual validation procedure appropriate to the claim. A citation by itself is not verification. The contract records an assessment; it does not perform source retrieval or validation.

## Approval semantics

An approval is bound to an exact `action_digest` using the format `sha256:<64 lowercase hexadecimal characters>`. A material change to the action requires a new approval request.

Allowed transitions:

- `pending` → `approved`, `rejected`, `expired`, or `revoked`
- `approved` → `revoked`
- `rejected`, `expired`, and `revoked` are terminal states

Expiry is explicit. The contract exposes a time comparison helper but does not automatically change state or perform approval workflows.

## Runtime integration

These contracts are not wired into `RuntimeEngine` in v0.1. Existing execution behavior and mandatory global Never Unlearn policy injection remain unchanged.

## Validation

Run:

```bash
ruff check .
pytest
```

The contract tests cover validation, strict field handling, serialization round-trips, evidence source requirements, and approval transitions.

## Security and maturity

GOD Framework remains in its architecture and foundation phase and is not production-ready. These models are not a substitute for secure persistence, authorization, audit storage, source verification, or a reviewed human-approval service. Do not use them as authorization evidence or process sensitive personal or enterprise data based on their presence alone.
