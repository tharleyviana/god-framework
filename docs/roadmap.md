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

## Phase 2 — Personalized Discovery
- [x] Optional user-provided JSONL conversation importer.
- [x] Explicit consent, include/exclude controls, bounded parsing, and untrusted-content labelling.
- [ ] Provider-specific export normalization and conversation pattern analysis.
- [ ] Agent recommendations and skill matching.

## Phase 3 — Agent Generation
- [ ] Agent builder and reusable template generation.
- [ ] Advanced permission model and interactive user approval.
- [ ] Configuration generation and review UX.

## Phase 4 — Activation and Runtime
- [x] Deterministic routing primitive.
- [ ] Single live entry point, specialist execution, and context handoff.
- [ ] Initial production runtime adapter.

## Phase 5 — Platform Expansion
- [ ] OpenAI adapter.
- [ ] Microsoft adapter.
- [ ] Web application and custom runtime.

## Phase 6 — Evolution and Human Growth
- [ ] Evaluation engine, controlled evolution, health monitoring, backup and recovery.
- [ ] Human Growth Engine.

## Phase 7 — Enterprise Readiness
- [ ] Tenant isolation, administrative controls, audit logging and enterprise deployment.
