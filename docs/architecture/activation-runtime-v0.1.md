# Activation and Runtime Layer v0.1

## Purpose
Connect the portable agent catalogue and discovery engine to a provider-neutral execution boundary. The core controls selection, permissions, capability validation, adapter compatibility, and execution evidence. A provider or locally managed runtime adapter performs the actual model/runtime call.

## Execution lifecycle
1. Accept a bounded request with a workspace identifier, request identifier, approved permissions, and optional conversation context.
2. Discover a specialist from the local catalogue.
3. Abstain with `needs_review` if the best outcome is composition or a capability gap. The runtime never silently creates or activates an agent.
4. Load the validated agent bundle.
5. Require explicit approval for the union of agent permissions and capability permissions.
6. Require every attached capability to have `validation_status=validated`.
7. Enforce each capability's `compatible_adapters` declaration when present.
8. Dispatch a typed payload to the explicitly supplied runtime adapter.
9. Return a typed outcome and non-sensitive lifecycle events.

## Trust and safety boundaries
- The core does not execute imported skill instructions as code.
- User-provided context is labelled untrusted in the adapter payload.
- The core does not infer permission from agent selection.
- Provider credentials and SDKs are outside the core package.
- Adapter exceptions are converted to a generic failure result; raw provider exception text is not returned or recorded.
- Audit events deliberately exclude user prompts, conversation text, credentials, and provider payloads.
- No adapter is silently selected. The caller must supply the adapter.

## Adapter contract
An adapter exposes a stable `adapter_id` and an `execute(RuntimePayload) -> str` method. It is responsible for provider-specific authentication, model invocation, tool policy, context formatting, timeouts, retries, and provider error handling. It must not grant permissions that were not approved by the caller.

The initial tests use a stub adapter. This verifies the orchestration boundary without making network calls, requiring secrets, or pretending that a real model was invoked.

## Status and limitations
Implemented:
- Local discovery-to-execution orchestration.
- Explicit permission gate and capability validation gate.
- Adapter compatibility checks.
- Typed request, payload, result, and audit events.
- Safe abstention for ambiguous matches and missing capabilities.
- Stub-adapter tests on supported Python versions.

Not implemented:
- A production OpenAI, Microsoft, or other provider adapter.
- Persistent conversations, workspace storage, or audit database.
- Tool execution, streaming, cancellation, retries, and asynchronous jobs.
- Natural-language intent classification independent of catalogue discovery.
- Deployment, credentials management, or user-facing activation UI.

The runtime is an executable orchestration core with a test adapter, not yet a live AI assistant.


## Mandatory global governance

Every payload dispatched by `RuntimeEngine` includes the immutable `golden-rule-never-unlearn` policy (v1.0.0, scope GLOBAL, mandatory). Runtime adapters are contractually required to enforce every mandatory policy. This policy is supplied by GOD Core, not by the selected agent bundle, so an individual agent cannot omit it. The Ollama adapter adds it to the system message.

This enforces the rule at the execution-instruction boundary. It does not create persistent memory or guarantee that model outputs obey instructions. Durable preservation still requires an authorized storage/retrieval implementation, provenance, versioning, read-back, and regression tests.
