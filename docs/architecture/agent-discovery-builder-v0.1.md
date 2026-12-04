# Agent Discovery Engine and Agent Builder v0.1

## Scope
This milestone implements a local, deterministic discovery and proposal workflow over the repository's registered starter library. It does not make model calls, install external skills, execute agents, or deploy to a provider runtime.

## Discovery sequence
1. Load `library/catalogue.json` and validate every referenced agent bundle.
2. Build an in-memory capability registry and validate dependency integrity.
3. Tokenize the user's stated need and compare it with agent purpose, responsibilities, identifiers, tags, and capability names/descriptions.
4. Rank matches with explainable term overlap. Agent purpose/responsibility matches have weight 2; explicit routing-tag matches have weight 3.
5. Recommend one of three strategies:
   - `reuse`: one strong existing agent match (score at least 9) that leads the next candidate by at least 3 points.
   - `compose`: registered capabilities match, but no single agent is an unambiguous best match (including close or tied agent matches).
   - `create`: no useful registered match; a new capability is needed before a useful agent can be proposed.
6. Return matched terms and explanations. The engine never installs or activates assets.

## Agent Lake and per-user ecosystem
The shared discovery catalogue and an individual user's selected agents are
separate concepts. See [GOD Agent Lake and Personalized Agent Ecosystem](agent-lake-and-personalized-ecosystem-v0.1.md).
The lake is a recommendation source; it is not installed wholesale for every
user. Only explicit user selections enter that user's ecosystem.

## Agent Builder
The builder accepts explicit agent identity, purpose, responsibilities, and selected registered capability IDs. It resolves capability dependencies and derives the permission set required by the selected capabilities. It creates an `AgentProposal` with status `proposed`.

A proposal becomes a portable `AgentBundle` only after the caller supplies explicit approval for every required permission. Approval validates the resulting bundle. This is not deployment or activation.

## Current limitations
- Matching is lexical and deterministic, not semantic or model-based.
- The catalogue is loaded from a local repository directory; persistent user/workspace catalogues are future work.
- Discovery cannot invent, download, or import missing skills.
- The 72-agent source package has not yet been provided; the current catalogue contains three starter agents only.
- No agent execution, live orchestration, provider adapter, or runtime handoff is included.
- Human review is required for permissions and for adding any new external capability.
