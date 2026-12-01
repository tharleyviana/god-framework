# ADR 0003: One Assistant, One Entry Point

- **Status:** Accepted
- **Decision:** The default user experience exposes one primary assistant entry point with automatic routing to available specialists.

## Context
Most users should not need to understand agent roles, orchestration, or capability selection.

## Decision
The Activation and Interaction Layer classifies requests, routes work where supported, preserves relevant context, and returns integrated results. Specialist selection remains available as an advanced option.

## Consequences
- Routing behavior needs evaluation and observable traces.
- Adapters must declare whether automatic routing is supported.
- A universal wake word or always-listening service is not assumed.
- The user-facing assistant identity is configurable.