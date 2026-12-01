# ADR 0002: Controlled and Reversible Evolution

- **Status:** Accepted
- **Decision:** Permanent ecosystem changes require explicit owner approval and must be versioned and reversible.

## Context
GOD Evolution Engine is intended to improve ecosystems continuously. Uncontrolled modification creates security, reliability, and trust risks.

## Decision
Separate observation, analysis, recommendation, approval, implementation, validation, and monitoring. Recommendations may be generated automatically. Permanent changes require owner approval.

## Consequences
- Every change needs a traceable record.
- Validation and rollback are part of the evolution workflow.
- Simplification and consolidation are first-class recommendations.
- Tests must verify that unapproved proposals do not alter active configuration.