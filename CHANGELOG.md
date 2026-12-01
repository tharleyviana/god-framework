# Changelog

All notable project changes are documented here.

## Unreleased

### Added
- Versioned portable ecosystem ZIP bundles with a manifest and SHA-256 integrity checks.
- Validated export/import for ecosystem and capability definitions.
- Archive structure, size-limit, duplicate-key, schema, dependency, and reference validation.
- Portable bundle documentation and automated round-trip/security tests.

### Security
- Export excludes credentials, conversation transcripts, and runtime deployment secrets by design.
- Import validates archive entries without extracting user-controlled paths.
