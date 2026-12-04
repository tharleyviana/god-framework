"""Deterministic, metadata-based routing; no model or tool execution occurs here."""
from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass


@dataclass(frozen=True)
class Route:
    agent_id: str
    matched_tags: tuple[str, ...]


def route_by_tags(intent_tags: Iterable[str], agent_catalogue: Iterable[dict]) -> Route | None:
    """Choose the agent with the strongest explicit tag overlap.

    Ties are resolved lexicographically for reproducibility. Empty or ambiguous
    matches return None; callers must not infer permission from a route.
    """
    requested = {tag.strip().lower() for tag in intent_tags if tag.strip()}
    if not requested:
        return None
    candidates: list[tuple[int, str, tuple[str, ...]]] = []
    for agent in agent_catalogue:
        agent_id = str(agent.get("id", "")).strip()
        tags = {str(tag).strip().lower() for tag in agent.get("routing_tags", [])}
        overlap = tuple(sorted(requested & tags))
        if agent_id and overlap:
            candidates.append((len(overlap), agent_id, overlap))
    if not candidates:
        return None
    candidates.sort(key=lambda item: (-item[0], item[1]))
    best = candidates[0]
    if len(candidates) > 1 and candidates[0][0] == candidates[1][0]:
        return None
    return Route(agent_id=best[1], matched_tags=best[2])
