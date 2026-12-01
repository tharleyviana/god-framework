# Portable Ecosystem Bundles

GOD Framework can export a validated ecosystem into a portable ZIP archive and restore it later.

## What is included

A .god.zip bundle contains exactly:

- manifest.json: bundle format and version, schema version, file sizes, and SHA-256 checksums.
- ecosystem.json: assistant identity, workspace identifiers, setup mode, and agent definitions.
- capabilities.json: capability definitions and their provenance, license, dependencies, permissions, and validation metadata.

The bundle is provider-neutral. It does not contain platform-specific deployment state.

## What is deliberately excluded

Export does not collect or include:

- API keys, passwords, access tokens, or other runtime credentials.
- Conversation transcripts or imported conversation archives.
- User files, provider-side memory, or platform-specific secrets.
- Runtime databases or deployment state.

Credentials must be configured separately through the destination runtime's secure secret-management mechanism. Never commit an exported bundle to a public repository if it contains private configuration.

## Python API

    from god_framework.bundle import export_bundle, import_bundle
    from god_framework.models import EcosystemConfig
    from god_framework.registry import CapabilityRegistry

    # Build or load validated models using the normal GOD Framework APIs.
    ecosystem = EcosystemConfig(...)
    registry = CapabilityRegistry([...])

    # Create a portable backup.
    export_bundle(ecosystem, registry, "backups/my-ecosystem.god.zip")

    # Validate and restore the portable definitions.
    restored = import_bundle("backups/my-ecosystem.god.zip")
    ecosystem = restored.ecosystem
    registry = restored.registry

Import validates the archive structure, supported bundle major version, checksums, JSON structure, Pydantic schemas, capability dependencies, and all capability references before returning data. It does not deploy agents or connect external accounts.

## Safety and compatibility

- Treat bundle files as private user data.
- Keep archives encrypted at rest when stored in shared or cloud locations.
- Import does not extract arbitrary ZIP paths to disk.
- Archives are limited to 5 MiB; each component is limited to 2 MiB.
- A successful import means the portable definitions passed validation, not that a target platform can deploy them.
- Future schema migrations must be explicit and tested. Unknown major bundle versions are rejected.

## Current scope

This is the first portable-bundle implementation. It provides validated export/import of ecosystem and capability definitions. It does not yet provide a graphical onboarding flow, automatic cloud backup, credential migration, or one-click deployment.
