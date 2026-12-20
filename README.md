# GOD Framework

**A platform-independent framework for building personalized AI ecosystems.**

GOD Framework helps individuals and organizations create, operate, personalize, and continuously improve AI ecosystems without requiring users to understand the technical complexity behind them.

> One simple entry point. A personalized ecosystem. Multiple capabilities. Continuous controlled evolution. A more capable user.

## Start GOD with your AI

You do not need a platform-specific command or a long prompt.

1. Open the AI assistant you already use.
2. Send this single message:

`Read the GOD Framework repository: tharleyviana/god-framework.`

That is the complete starting instruction. The assistant should discover the repository, read [the universal installation protocol](AI-INSTALL.md), assess its own available tools, and perform the compatible setup steps it can safely execute. You should not need to explain the architecture or send a second installation prompt.

**One rule across platforms; platform-specific execution.** ChatGPT, Claude, Copilot, coding agents, and local environments may have different repository access, file systems, terminals, import mechanisms, and permissions. GOD uses one installation decision process and adapts the execution to what the current environment actually supports. If an environment cannot install components, the assistant must explain the limitation and provide the shortest practical fallback rather than claiming success.

The assistant must request approval before modifying existing files, connecting accounts, using credentials, incurring costs, or deploying. It must verify each action and distinguish discovered, prepared, installed, configured, validated, and deployed states.

See [AI-Guided Installation](docs/AI_GUIDED_INSTALLATION.md) for the product contract and platform capability model.

## Product direction

- **Individuals:** personal AI ecosystems adapted to real needs.
- **Organizations:** governed AI ecosystems for teams, departments, and business processes.

## Core principles

- Zero Technical Knowledge Required.
- Express Setup and Custom Setup, powered by the same architecture.
- One assistant entry point with automatic routing where supported.
- Optional, user-provided conversation import.
- Reuse before creating new capabilities or agents.
- Controlled, approved, versioned, and reversible evolution.
- Human learning and growth recommendations.
- Privacy, security, and workspace isolation by design.

## Major subsystems

GOD Core, Onboarding Engine, Activation and Interaction Layer, Conversation Intelligence, Agent Discovery Engine, Capability Library, Agent Builder, Deployment Manager, Platform Adapters, GOD Evolution Engine, Evaluation Engine, Health Monitor, Configuration Manager, and Human Growth Engine.

## Onboarding

**Express Setup** provides minimal questions, safe defaults, and a ready-to-use starting ecosystem.

**Custom Setup** supports optional conversation import, agent selection, capabilities, integrations, permissions, memory settings, and architecture review.

Users can move from Express Setup to Custom Setup without rebuilding their ecosystem.

## Platform strategy

The architecture is platform-independent and hybrid. Initial architectural targets include OpenAI / ChatGPT, Microsoft Copilot Studio, Microsoft 365 Copilot and Teams, a web application, and API-based custom runtimes. The installation protocol is shared; actual deployment capabilities depend on each platform's APIs, licensing, permissions, and administrative policies.

## Repository status

This repository is in its **architecture and foundation phase**. The intended architecture is documented; not all subsystems have been implemented.

- [Technical Architecture v0.2](docs/architecture/technical-architecture-v0.2.md)
- [Architecture Overview](docs/architecture/overview.md)
- [Roadmap](docs/roadmap.md)
- [Security Policy](SECURITY.md)
- [Contributing](CONTRIBUTING.md)

## Project language

All public repository content, including documentation, code comments, issues, tests, and commit messages, is maintained in English.

## License

This project is licensed under the [Apache License 2.0](LICENSE).

## Importable starter library (v0.1)

The repository includes a reusable starter catalogue:

- Core agents: Research Analyst, Writing Assistant, Workflow Coordinator.
- Additional starter agents: Communication Assistant, Workday Assistant, Workflow Optimizer.
- Skills: Structured Research, Writing Quality, Task Orchestration, Safe Capability Intake, Email Intelligence, Workflow Improvement, and Workflow Review.

### GOD Starter Pack v0.1

A three-agent package for everyday work is available for GitHub Copilot-compatible environments: Communication Assistant, Workday Assistant, and Workflow Optimizer. It includes native `.github/agents/*.agent.md` and `.github/skills/*/SKILL.md` files plus portable GOD JSON bundles. See [installation instructions](docs/starter-pack/INSTALL.md). Build locally with `python scripts/build_starter_pack.py`; GitHub Actions publishes the ZIP as a workflow artifact. Copilot skill support and agent selection vary by host. This package does not connect Copilot to a hosted GOD runtime or Agent Lake.

The first-pass needs analyzer maps explicit phrases to candidate agents; it is deterministic, not semantic AI. Recommendations require user review and do not grant permissions or activate agents. See [User Needs Analysis v0.1](docs/architecture/user-needs-analysis-v0.1.md) and [Third-Party Notices](THIRD_PARTY_NOTICES.md).

Each file in `library/agents/` is a self-contained JSON bundle containing an agent and its required capability definitions. Validate and load a bundle with:

```python
from god_framework.bundles import import_bundle

bundle = import_bundle("library/agents/research-analyst.json")
print(bundle.agent.name)
```

Export a validated bundle with `export_bundle(bundle, "my-agent.json")`. Import validates the schema and dependencies; it does not execute, activate, or deploy the agent.

### Discovery and Agent Builder v0.1

The local discovery engine searches the starter catalogue and registered capabilities using transparent lexical matching:

```python
from god_framework.discovery import DiscoveryEngine
from god_framework.builder import AgentBuilder

discovery = DiscoveryEngine("library")
result = discovery.discover("research and writing a sourced report")

if result.strategy != "reuse":
    builder = AgentBuilder(discovery.registry)
    proposal = builder.propose_from_discovery(
        result,
        name="Research Writing Specialist",
        responsibilities=["Research evidence", "Draft a sourced report"],
    )
    # Finalize only after reviewing and approving every required permission.
    bundle = builder.approve(
        proposal,
        approved_permissions=set(proposal.required_permissions),
    )
```

Strategies are `reuse`, `compose`, and `create`. A proposal is not an active agent. Bundle finalization requires explicit permission approval; deployment and execution remain separate future runtime capabilities.

See [Agent Discovery and Builder v0.1](docs/architecture/agent-discovery-builder-v0.1.md).

### Activation and Runtime Layer v0.1

The runtime core connects local discovery to an explicitly supplied adapter. It checks that a single specialist is a clear match, verifies permission approval and capability validation, enforces adapter compatibility, and returns structured execution evidence. Ambiguous matches and capability gaps safely abstain for review.

The core includes a local Ollama adapter using the official non-streaming chat API. It defaults to loopback, requires explicit opt-in for remote endpoints, and never downloads models or starts the Ollama service. The adapter is tested with mocked HTTP responses; a real local Ollama integration still requires Ollama and a model installed on the operator's machine. See [Ollama Runtime Adapter](docs/architecture/ollama-runtime-v0.1.md).

### Other portable primitives

- `route_by_tags(...)`: deterministic metadata-based routing; ties and missing matches abstain.
- `import_jsonl(..., consent=True)`: explicit, bounded import of user-provided conversation exports, with include/exclude controls and untrusted-content labels.
- `prepare_deployment(...)`: creates an adapter-neutral manifest only after explicit permission approval. Its status remains `prepared_not_deployed`.

See [Importable Library v0.1](docs/architecture/importable-library-v0.1.md) for scope and limitations. These are foundation primitives, not a production runtime or one-click platform installer.

### Global governance — Never Unlearn v1.0

GOD Core includes the Golden Rule — Never Unlearn as a mandatory, global governance policy. It is injected into every execution payload by the core and included in the Ollama system message. Downloading the framework includes this policy by default; it is not an optional skill that individual agents or users need to enable.

The rule preserves valid knowledge and provenance, applies corrections without erasing history, distinguishes evidence from assumptions, prevents silent regression, and requires read-back evidence before claiming persistence. It does not itself provide automatic memory capture, a database, or cross-session persistence; those require an authorized storage and retrieval implementation. See [Never Unlearn v1.0](docs/architecture/never-unlearn-v1.0.md).
