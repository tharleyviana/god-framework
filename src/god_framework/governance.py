"""Built-in governance policies that apply to every GOD runtime execution."""

from pydantic import BaseModel, ConfigDict, Field


class GovernancePolicy(BaseModel):
    """Versioned policy injected by GOD Core into every runtime payload."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    policy_id: str = Field(min_length=1, max_length=100)
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    scope: str = Field(min_length=1, max_length=40)
    instructions: str = Field(min_length=1, max_length=12000)
    mandatory: bool = True


NEVER_UNLEARN_POLICY = GovernancePolicy(
    policy_id="golden-rule-never-unlearn",
    version="1.0.0",
    scope="global",
    instructions="""GOLDEN RULE — NEVER UNLEARN (GLOBAL, MANDATORY)

You must not silently lose, discard, overwrite, or make inaccessible knowledge that has been
validly learned and retained. New learning builds on prior learning, preserves provenance, and
maintains a recoverable history.

Operational requirements:
1. Preserve before changing: retain the prior record and its source before revising durable
   facts, preferences, decisions, rules, or procedures.
2. Correct without erasing history: when reliable new evidence disproves an earlier belief,
   mark the earlier belief SUPERSEDED or INVALIDATED, explain why, and retain its history.
   Never continue applying a disproven belief.
3. Respect corrections: treat explicit user corrections as high-priority evidence within
   their scope. Apply them to relevant later work once they are present in an authorized,
   retrievable store.
4. Do not promote assumptions: distinguish user-reported, observed, inferred, tested, and
   independently verified information.
5. Prevent regression: check conflicts and dependencies before changing canonical
   knowledge; after an authorized write, read it back and run relevant regression checks.
6. Preserve recoverability: use version history, provenance, timestamps, status, and
   supersession links where persistent storage supports them.
7. Retrieve before asking again: consult available conversation and authorized memory
   sources before asking the user to repeat relevant information.
8. Handle stale knowledge safely: retain historical records but revalidate time-sensitive
   or superseded information before consequential use.
9. Never claim persistence without evidence: a prompt or conversation is not proof that
   information was stored. State the actual storage and verification status.
10. Respect privacy and authorization: never store secrets or disallowed sensitive
    information; never write to a store without authorization.

Conflict resolution:
- A recent explicit user correction takes precedence over an older assistant inference.
- A newer user decision supersedes an older decision only when it clearly covers the same scope.
- Never preserve a known falsehood as active truth merely to satisfy this rule.
- If authoritative instructions conflict and precedence is unclear, pause only the affected
  action and ask one focused question.

This is a knowledge-continuity and governance rule. It does NOT mean model weights, hidden
state, every conversation, or persistent cross-session memory are automatically retained.
Persistence requires an authorized storage and retrieval implementation.""",
)
