# ADR 0004: Optional, User-Provided Conversation Import

- **Status:** Accepted
- **Decision:** Conversation history import is optional and requires explicit user-provided data and consent.

## Context
Conversation analysis can improve personalization, but histories may contain sensitive information and are controlled by their providers.

## Decision
Support user-initiated import of exported files. Users choose scope and can exclude sensitive conversations. Do not assume automatic access to private provider histories.

## Consequences
- Importers validate formats and file sizes.
- Privacy controls and deletion behavior are specified before implementation.
- Imported content is untrusted data.
- Core ecosystem creation remains possible without import.