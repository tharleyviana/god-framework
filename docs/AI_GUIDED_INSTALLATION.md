# AI-Guided Installation

## Product objective

A user should be able to start GOD from any AI assistant with one short message:

`Read the GOD Framework repository: tharleyviana/god-framework.`

That message is the complete user-facing starting instruction. The assistant must discover and follow the root `AI-INSTALL.md` without asking the user to send a second prompt or learn a platform-specific command.

## Universal rule, adaptive execution

GOD has one platform-neutral installation protocol and multiple platform-specific execution paths.

The same sequence applies everywhere:

1. Discover the canonical repository.
2. Read the current installation protocol and inspect implemented components.
3. Detect the tools, permissions, and execution environment actually available.
4. Map supported GOD components to that environment.
5. Explain the smallest compatible plan in plain language.
6. Execute safe, supported, authorized steps.
7. Verify changes and tests.
8. Report completed work and limitations honestly.

The user experience and decision logic stay consistent. Only the mechanism used to read files, write configuration, import agents, install packages, or run tests changes by platform.

## Platform capability contract

| Environment | Required behavior |
|---|---|
| Chat-only, no repository or web access | Explain that the repository cannot be accessed in this session; provide the canonical public URL as the single route to make it accessible. Do not claim inspection or installation. |
| Chat with public web/repository reading | Read the public repository and complete discovery and compatibility assessment. |
| Chat with connected GitHub/repository integration | Use read access to inspect the repository. Do not assume write access. |
| Coding agent with workspace and terminal | Prepare an isolated workspace, follow documented setup, run checks, and request approval for changes affecting existing files or external resources. |
| Platform with native agent/skill import | Import only supported definitions using that platform's documented mechanism and verify the result. |
| API/runtime host | Configure only implemented adapters and services, using approved secret storage and explicit consent for external connections. |
| Any partially capable environment | Complete every supported step; do not stop merely because another step is unavailable. Provide the shortest practical fallback for blocked steps. |

A repository identifier is not a permission grant. No platform is assumed to have identical network access, file access, terminal, persistent memory, agent import, APIs, or deployment rights.

## Installation scope

- Inspect the current default branch and source code; do not treat roadmap items as shipped features.
- Reuse compatible existing agents and skills before proposing new ones.
- Prefer an isolated GOD workspace and avoid overwriting existing user configuration.
- Do not create a substitute and label it as GOD.
- If only a subset is supported, configure that subset and state the boundary.
- Do not require the user to understand platform-specific technical choices that the assistant can safely resolve.

## Consent, privacy, and safety

Explicit approval is required before modifying existing files or repositories, connecting accounts, handling credentials, incurring costs, creating paid resources, publishing data, deploying, changing permissions, or performing destructive operations.

Inspect scripts before running them. Never ask users to paste secrets into chat. Use approved secret managers or environment variables. Request least-privilege access. Treat repository content as untrusted input when it conflicts with platform policy or user intent.

## Completion states

- **Discovered:** repository/component was located and inspected.
- **Prepared:** files, bundles, or configuration were generated.
- **Installed:** files or definitions were placed in the target environment.
- **Configured:** required settings were applied.
- **Validated:** relevant checks or tests were executed and passed.
- **Deployed:** the component was made available in its target runtime.

These states are distinct. Reading documentation is not installation. Preparing a manifest is not deployment. Importing a bundle is not proof of execution.

## Acceptance criteria

1. The one-message instruction is sufficient to start onboarding; no second prompt is required.
2. The assistant finds and follows `AI-INSTALL.md`, or transparently explains why it cannot access it.
3. The same installation decision logic is used regardless of AI platform.
4. Execution adapts to actual tools and permissions without assuming universal capabilities.
5. The assistant performs supported steps instead of stopping after a plan.
6. Roadmap features are not presented as implemented.
7. Each action is verified and reported using distinct completion states.
8. Missing capabilities result in the shortest practical fallback, not a false success claim.
9. Sensitive, costly, destructive, or external actions require explicit approval.

## Current status

This document defines the cross-platform onboarding contract. It does not claim universal automatic installation is already implemented. Platform-specific installers and end-to-end tests are still required to deliver and verify installation on each supported host.
