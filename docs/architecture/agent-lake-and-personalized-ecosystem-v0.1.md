# GOD Agent Lake and Personalized Agent Ecosystem v0.1

## Architecture decision

GOD separates the shared pool of discoverable agent assets from each user's
selected ecosystem.

`GOD Agent Lake` is a read-only catalogue of validated, versioned agent
bundles. It is available to the onboarding and discovery process as a source
of recommendations. It is not a list of agents that every user receives.

`Personalized Agent Ecosystem` contains only agents that an individual user
has explicitly selected. Discovery does not install, select, activate, or
execute an agent.

## Lifecycle

1. Onboarding gathers the user's goals, tasks, preferences, and constraints.
2. The Discovery Engine searches the Agent Lake and returns ranked,
   explainable recommendations.
3. The user reviews an agent bundle and its capabilities, permissions,
   dependencies, provenance, compatibility, and validation status.
4. Only after explicit user approval can the agent be added to that user's
   Personalized Agent Ecosystem.
5. Permission approval, runtime activation, and execution remain separate
   controls governed by the existing Builder and Runtime layers.

## Isolation and non-goals

- The full Agent Lake is not copied into every user's ecosystem.
- A recommendation is not an installation or activation.
- No agent receives permissions merely by being selected.
- One user's selected-agent set does not alter another user's ecosystem.
- The v0.1 ecosystem object is in-memory only; durable per-user storage and
  tenant isolation require a later persistence implementation.
- The lake does not execute bundle instructions or third-party code.

## Current catalogue status

The repository currently contains three validated starter agents:
Research Analyst, Writing Assistant, and Workflow Coordinator. This is the
initial seed catalogue, not the requested 72-agent package.

The 72-agent source package has not yet been supplied or identified. GOD must
not fabricate missing agents or label the current three-agent catalogue as a
72-agent library. Once the source is available, each bundle must pass schema,
dependency, permission, provenance, license, compatibility, and security
review before being admitted to the shared lake.

## Python API

```python
from god_framework.agent_lake import AgentLake, PersonalizedAgentEcosystem

lake = AgentLake("library")
ecosystem = PersonalizedAgentEcosystem(user_id="user-123")

recommendations = lake.discover("I need help with research and reporting")
# Recommendations do not change the user's ecosystem.

ecosystem.select(
    lake,
    "research-analyst",
    user_approved=True,
)
```

The v0.1 implementation is a local read-only catalogue plus an in-memory
per-user selection object. It is an architectural foundation, not a hosted
multi-tenant service.
