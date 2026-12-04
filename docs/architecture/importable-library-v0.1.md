# Importable Agent and Skill Library v0.1

## Purpose
Provide concrete, versioned starter assets that can be validated and imported without executing third-party code.

## Included starter catalogue
- Agents: Research Analyst, Writing Assistant, Workflow Coordinator.
- Skills: Structured Research, Writing Quality, Task Orchestration, Safe Capability Intake.

Each agent JSON bundle includes its agent definition and the capability definitions it requires. Skill instructions are supplied as data, not executable code. All starter assets use Apache-2.0 licensing and identify their source.

## Import and export
`god_framework.bundles.import_bundle(path)` reads a user-selected JSON file, validates its schema and capability dependencies, and returns a typed bundle. `export_bundle(bundle, path)` writes the validated portable representation. Import does not activate the agent, execute instructions, install integrations, or grant permissions.

## Routing
The initial router accepts explicit intent tags and a catalogue containing agent routing tags. It is deterministic, abstains when no agent matches or when top candidates tie, and does not execute the selected agent. A model-based intent classifier and live handoff are future adapter responsibilities.

## Conversation portability
The initial importer accepts user-provided JSONL only. Explicit consent is required; callers can include or exclude conversation IDs. File size, record count, message count, roles, and text types are bounded. Imported content is labelled untrusted and is never executed. There is no automatic access to provider conversation histories.

## Deployment
The initial deployment manager creates an adapter-neutral manifest and checks requested agent permissions against an explicit approval set. The manifest status is `prepared_not_deployed`. It does not claim to install or activate agents on ChatGPT, Copilot, or any external runtime.

## Security limitations
The starter library is a development asset, not a production-ready hosted service. Do not import sensitive conversation exports into an untrusted environment. External bundles require provenance, license, permission, schema, and security review before use.
