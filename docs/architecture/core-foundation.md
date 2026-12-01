# Core Foundation — Initial Implementation

**Status:** Initial implementation proposed in pull request  
**Scope:** Portable contracts, capability registry, and automated validation

## Goals

The first executable layer establishes provider-neutral contracts before agent execution or platform integrations are introduced.

It includes:

- Versioned Pydantic models for capabilities, agents, and ecosystem configurations.
- A shared ecosystem schema for Express Setup and Custom Setup.
- Capability provenance, licensing, compatibility, permissions, risk, and validation metadata.
- An in-memory registry with duplicate detection, missing-dependency checks, cycle detection, and dependency resolution.
- Validation of capability references used by agents and ecosystem configurations.
- Continuous Integration (CI) on Python 3.11 and 3.12.

## Deliberate limitations

- The registry is in-memory; persistence and database selection are deferred.
- No provider SDK, credentials, external API, or paid service is required.
- The models define contracts; they do not imply that agents can already execute.
- Conversation ingestion, automatic routing, deployment, and autonomous evolution are not implemented by this foundation.
- The initial schema version is explicit and will require migration rules before incompatible changes.

## Local development

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
ruff check .
pytest
```

On Windows PowerShell, activate the environment with:

```powershell
.venv\Scripts\Activate.ps1
```

## Acceptance criteria

- Invalid identifiers and malformed versions are rejected.
- Unknown model fields are rejected.
- Express and Custom Setup share the same ecosystem schema.
- Capabilities require source and license metadata.
- Duplicate capability identifiers are rejected.
- Missing dependencies and dependency cycles are rejected.
- Agent and ecosystem capability references are validated.
- Dependency resolution is deterministic and dependency-first.
- CI runs lint and tests on supported Python versions.
