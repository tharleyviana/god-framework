# Project Roadmap

This roadmap describes intended phases, not promised delivery dates. A phase is complete only when its acceptance criteria and tests are satisfied.

## Phase 0 — Foundation
- [x] Public repository, architecture, security and contribution policies.
- [x] Portable schemas, automated validation, tests, linting and Continuous Integration (CI).

## Phase 1 — Portable Ecosystem Foundation
- [x] User/workspace configuration and agent/capability schemas.
- [x] Starter agent and skill catalogue with importable JSON bundles.
- [x] Bundle schema validation, dependency validation, and JSON export.
- [x] Deterministic metadata-based routing with safe abstention.
- [x] Adapter-neutral deployment manifest with explicit permission approval.
- [ ] Persistent workspace storage and configuration migration tooling.
- [ ] Persistent Never Unlearn memory lifecycle: capture, provenance, supersession, retrieval, read-back, backup and restore.

## Phase 2 — Personalized Discovery
- [x] Optional user-provided JSONL conversation importer.
- [x] Explicit consent, include/exclude controls, bounded parsing, and untrusted-content labelling.
- [x] Local agent and capability discovery with explainable lexical matching.
- [x] First-pass deterministic user-needs signals and explainable recommendations (not semantic understanding).
- [x] Six-agent local starter catalogue and three-agent workplace starter pack.
- [x] GitHub Copilot native custom-agent and Agent Skills files with a generated ZIP artifact.
- [x] Reuse-first strategy selection: reuse, compose, or identify a capability gap.
- [ ] Provider-specific export normalization and conversation pattern analysis.
- [ ] Semantic discovery and agent recommendations from analyzed conversation patterns.

## Phase 3 — Agent Generation
- [x] Agent proposal builder from registered capabilities.
- [x] Dependency resolution and permission derivation.
- [x] Explicit permission approval before portable bundle finalization.
- [ ] Agent builder UX and reusable template generation.
- [ ] Advanced permission model and interactive user approval.
- [ ] Configuration generation and review UX.

## Phase 4 — Activation and Runtime
- [x] Deterministic metadata routing primitive.
- [x] Provider-neutral runtime orchestration, permission gates, compatibility checks, and audit events.
- [x] Mandatory global Never Unlearn governance policy injected by GOD Core into every runtime payload.
- [x] Stub-adapter integration tests for the execution boundary.
- [ ] Single live entry point, persistent context handoff, and user-facing activation.
- [x] Initial local runtime adapter for Ollama, with explicit endpoint policy and mocked HTTP tests.
- [ ] Live Ollama integration test on a machine with Ollama and a model installed.
- [ ] User-facing activation and runtime configuration.

## Phase 5 — Platform Expansion
- [ ] OpenAI adapter.
- [ ] Microsoft adapter.
- [ ] Web application and custom runtime.

## Phase 6 — Evolution and Human Growth
- [ ] Evaluation engine, controlled evolution, health monitoring, backup and recovery.
- [ ] Human Growth Engine.

## Phase 7 — Enterprise Readiness
- [ ] Tenant isolation, administrative controls, audit logging and enterprise deployment.
