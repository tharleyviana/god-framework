# ADR 0001: Platform-Independent Core

- **Status:** Accepted
- **Decision:** The GOD Framework core remains independent of any single AI provider or deployment platform.

## Context
The product targets individuals and organizations that may use different AI platforms. Provider-specific architecture would limit portability and create unnecessary coupling.

## Decision
Use portable core schemas and explicit platform adapters. Provider-specific authentication, tool invocation, memory behavior, deployment, and activation remain inside adapters.

## Consequences
- Adapter contracts require deliberate design.
- Platform capability differences must be represented explicitly.
- Core tests can run without live provider credentials.
- New platforms can be integrated without redesigning the entire core.