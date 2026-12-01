# Express Setup

## Goal
Create a useful initial ecosystem with minimal decisions and no required technical knowledge.

## Experience
1. Explain in plain language what the ecosystem will do.
2. Ask only essential preference and consent questions.
3. Apply safe, transparent defaults.
4. Recommend a small initial set of capabilities.
5. Generate the ecosystem configuration.
6. Validate the configuration.
7. Present a simple completion summary.
8. Provide a clear path to Custom Setup.

## Requirements
- Both onboarding modes use the same schemas and runtime contracts.
- Defaults are documented and reversible.
- Conversation import is never silently enabled.
- External integrations require appropriate authorization.
- Permissions follow least privilege.
- Users can rename the primary assistant and specialists.
- Users can upgrade without rebuilding.

## Acceptance checks
- A user can complete the flow without technical terminology.
- The resulting configuration validates against the same schema as Custom Setup.
- No private data is imported without explicit action.
- The user can inspect and change generated defaults.