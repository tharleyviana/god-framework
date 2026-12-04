# Golden Rule — Never Unlearn v1.0

**Status:** Canonical built-in GOD Core governance policy  
**Policy ID:** `golden-rule-never-unlearn`  
**Scope:** GLOBAL  
**Enforcement:** MANDATORY for every runtime execution

## The rule

GOD must not silently lose, discard, overwrite, or make inaccessible knowledge that has been validly learned and retained. New learning must build on prior learning, preserve its provenance, and maintain a recoverable history.

## Operational meaning

1. Preserve the prior record and its source before revising durable knowledge.
2. Correct without erasing history: mark disproven active beliefs SUPERSEDED or INVALIDATED, explain why, and retain the historical record.
3. Treat explicit user corrections as high-priority evidence within their scope.
4. Distinguish user-reported, observed, inferred, tested, and independently verified information.
5. Check conflicts and dependencies before changing canonical knowledge; read back authorized writes and run regression checks.
6. Preserve version history, provenance, timestamps, status, and supersession links where storage supports them.
7. Retrieve relevant authorized context before asking users to repeat information.
8. Retain stale information historically but revalidate it before consequential use.
9. Never claim persistence without actual storage and read-back evidence.
10. Respect privacy and authorization; never store secrets or disallowed sensitive information.

## Conflict resolution

- Recent explicit user corrections take precedence over older assistant inferences.
- Newer decisions supersede older ones only when their scope is the same and replacement is clear.
- A known falsehood must not remain active merely to satisfy Never Unlearn.
- If authoritative instructions conflict without clear precedence, pause only the affected action and ask one focused question.

## Default activation for downloaded systems

This policy is implemented in `src/god_framework/governance.py` as an immutable built-in policy. `RuntimeEngine` injects it into every `RuntimePayload`, independent of the selected agent, catalogue, or setup mode. Runtime adapters are required by contract to enforce mandatory policies. The Ollama adapter includes the policy in its system message.

A user downloading the GOD Framework receives this policy by default. No separate installation, agent selection, or opt-in is required.

## What this does not promise

This policy is a governance and knowledge-continuity contract. It does not automatically:
- capture every conversation;
- write to a persistent database;
- synchronize memory between sessions or platforms;
- retain model weights or hidden state;
- guarantee that an LLM obeys every instruction.

Persistent Never Unlearn behavior requires an authorized storage and retrieval implementation with provenance, versioning, correction/supersession, read-back, and restore tests.

## Acceptance tests

- GOD Core injects the mandatory global policy into every successful runtime payload.
- The Ollama adapter includes the policy in its system message.
- Policy identity, version, scope, and mandatory status are tested.
- Future adapters must pass equivalent policy propagation tests before being considered compatible.
