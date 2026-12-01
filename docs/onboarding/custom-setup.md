# Custom Setup

## Goal
Give users control over personalization without making technical configuration mandatory.

## Available choices
- Optional import of user-provided conversation exports.
- Import scope and sensitive conversation exclusions.
- Agent selection, naming, and responsibilities.
- Capability and skill selection.
- Integration configuration.
- Permission review.
- Memory configuration.
- Ecosystem architecture review.

## Requirements
- Explain the benefit and privacy implications of import before requesting files.
- Never imply automatic access to provider account histories.
- Treat imported data as untrusted.
- Show proposed agents and capabilities before activation.
- Identify redundant capabilities and overlapping responsibilities.
- Allow users to defer advanced decisions.
- Preserve a path back to simple defaults.

## Acceptance checks
- Each optional data source has explicit consent.
- Users can exclude selected conversations.
- Users can review proposed configuration before activation.
- Resulting configurations are compatible with Express Setup schemas.