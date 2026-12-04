# Security Policy

## Scope
GOD Framework is an early-stage development project. The import, routing, and deployment-manifest primitives are not a production runtime and have not undergone an independent security audit.

## Reporting a vulnerability
Do not publish exploitable vulnerability details in a public issue. Use GitHub's private vulnerability reporting feature if enabled. Otherwise, contact the repository maintainer through a private channel listed on the GitHub profile.

Include a concise description, affected component or commit, reproduction steps, potential impact, and suggested mitigation. Do not include real credentials, private user data, or third-party secrets.

## Import security
- Conversation import is opt-in and requires explicit consent at the API call.
- Only user-provided JSONL is accepted by the initial importer; there is no provider-account scraping or automatic history access.
- Imported message content is untrusted data. It must never be elevated to system/developer instructions or executed.
- The importer enforces a 5 MiB file limit, 10,000-record limit, 2,000-message-per-conversation limit, allowed message roles, and text-only message content.
- Agent bundles are JSON data; importing a bundle does not execute code, activate an agent, or grant permissions.
- Requested permissions must be explicitly approved before a deployment manifest can be prepared.
- External assets require provenance, license, dependency, compatibility, and security review.

## Data handling
Do not commit credentials, API keys, private conversation exports, personal memory, or enterprise data. Use synthetic fixtures in tests. Keep personal ecosystem configurations separate from this public repository.

## Current security posture
The project is not production-ready. The deployment manifest is adapter-neutral and does not install agents. No independent penetration test, tenant-isolation certification, or production authorization review has been completed. Do not use it to process sensitive personal or enterprise data until implementation, testing, and security review are complete.
