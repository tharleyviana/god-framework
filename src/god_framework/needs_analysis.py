"""Explainable first-pass needs analysis; no model calls or automatic activation."""
from __future__ import annotations

from dataclasses import dataclass

from god_framework.agent_lake import AgentLake
from god_framework.discovery import DiscoveryMatch


@dataclass(frozen=True)
class NeedSignal:
    domain: str
    matched_terms: tuple[str, ...]
    rationale: str


@dataclass(frozen=True)
class NeedsAnalysis:
    stated_need: str
    signals: tuple[NeedSignal, ...]
    candidate_agents: tuple[DiscoveryMatch, ...]
    recommended_agent_ids: tuple[str, ...]
    explanation: tuple[str, ...]
    requires_user_review: bool = True


_RULES = {
    "communication": (
        (
            "email", "emails", "write", "writing", "reply", "respond", "inbox",
            "message", "communication",
        ),
        "writing assistant email writing communication",
        "The user mentioned workplace communications.",
    ),
    "workday": (
        (
            "task", "tasks", "organize", "organise", "prioritize", "prioritise",
            "deadline", "schedule", "follow-up", "workflow", "workday",
        ),
        "workflow coordinator task planning",
        "The user mentioned organizing work, priorities, or follow-ups.",
    ),
    "workflow-improvement": (
        (
            "improve", "improvement", "bottleneck", "repetitive", "automation",
            "automate", "blind", "inefficient", "optimize", "optimise", "process",
        ),
        "workflow optimizer process improvement automation",
        "The user mentioned repetitive work or process improvement.",
    ),
}


def analyze_user_needs(
    user_input: str,
    lake: AgentLake,
    *,
    max_agents: int = 3,
) -> NeedsAnalysis:
    """Map explicit user language to explainable candidate-agent recommendations."""
    if not isinstance(user_input, str) or not user_input.strip():
        raise ValueError("user_input must be non-empty.")
    if not 1 <= max_agents <= 3:
        raise ValueError("max_agents must be between 1 and 3.")

    normalized = user_input.casefold()
    signals = []
    queries = []
    for domain, (terms, query, rationale) in _RULES.items():
        matched = tuple(term for term in terms if term in normalized)
        if matched:
            signals.append(NeedSignal(domain, matched, rationale))
            queries.append(query)

    if not queries:
        queries = [user_input]

    matches = {}
    for query in queries:
        result = lake.discover(query, limit=10)
        for match in result.agent_matches:
            previous = matches.get(match.item_id)
            if previous is None or match.score > previous.score:
                matches[match.item_id] = match

    ranked = tuple(
        sorted(matches.values(), key=lambda item: (-item.score, item.item_id))[:max_agents]
    )
    reasons = tuple(signal.rationale for signal in signals)
    if not reasons:
        reasons = ("No predefined need pattern matched.",)

    explanation = reasons + (
        "Recommendations require user review; they do not grant permissions or activate agents.",
        "This analyzer is deterministic phrase matching, not deep semantic understanding.",
    )
    return NeedsAnalysis(
        stated_need=user_input.strip(),
        signals=tuple(signals),
        candidate_agents=ranked,
        recommended_agent_ids=tuple(item.item_id for item in ranked),
        explanation=explanation,
    )
