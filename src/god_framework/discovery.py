"""Deterministic discovery of reusable agents and capabilities.

This first implementation deliberately uses transparent lexical matching. It
makes no model/API calls and never installs or executes a discovered asset.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from god_framework.bundles import AgentBundle, import_bundle
from god_framework.models import CapabilityDefinition
from god_framework.registry import CapabilityRegistry

_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9-]{1,}")
_STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "for", "from",
    "help", "i", "in", "is", "it", "me", "my", "of", "on", "or", "our",
    "please", "should", "that", "the", "this", "to", "want", "with", "you",
    "need", "make", "build", "create",
}


def _tokens(value: str) -> set[str]:
    return {token for token in _TOKEN_RE.findall(value.lower()) if token not in _STOP_WORDS}


@dataclass(frozen=True)
class DiscoveryMatch:
    """A scored, explainable catalogue match."""

    item_id: str
    name: str
    score: float
    matched_terms: tuple[str, ...]
    kind: str


@dataclass(frozen=True)
class DiscoveryResult:
    """Recommendations from the discovery engine, not an execution plan."""

    query: str
    strategy: str
    agent_matches: tuple[DiscoveryMatch, ...]
    capability_matches: tuple[DiscoveryMatch, ...]
    recommended_capability_ids: tuple[str, ...]
    selected_agent_id: str | None
    explanation: tuple[str, ...]


class DiscoveryEngine:
    """Search a local starter catalogue and its validated agent bundles."""

    def __init__(self, library_root: str | Path) -> None:
        self.library_root = Path(library_root)
        catalogue_path = self.library_root / "catalogue.json"
        try:
            catalogue = json.loads(catalogue_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise ValueError(f"Unable to load agent catalogue: {exc}") from exc
        if not isinstance(catalogue, dict) or not isinstance(catalogue.get("agents"), list):
            raise ValueError("Agent catalogue must contain an agents array.")

        self._agents: dict[str, tuple[AgentBundle, set[str]]] = {}
        capabilities: dict[str, CapabilityDefinition] = {}
        for entry in catalogue["agents"]:
            if not isinstance(entry, dict):
                raise ValueError("Catalogue entries must be JSON objects.")
            agent_id = entry.get("id")
            relative_bundle = entry.get("bundle")
            tags = entry.get("routing_tags", [])
            if not isinstance(agent_id, str) or not isinstance(relative_bundle, str):
                raise ValueError("Each catalogue entry needs an id and bundle path.")
            if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
                raise ValueError(f"Invalid routing tags for agent '{agent_id}'.")
            bundle_path = (self.library_root / relative_bundle).resolve()
            if self.library_root.resolve() not in bundle_path.parents:
                raise ValueError("Bundle paths must remain inside the library directory.")
            bundle = import_bundle(bundle_path)
            if bundle.agent.id != agent_id:
                raise ValueError(
                    f"Catalogue id does not match bundle agent '{agent_id}'."
                )
            self._agents[agent_id] = (bundle, _tokens(" ".join(tags)))
            for capability in bundle.capabilities:
                existing = capabilities.get(capability.id)
                if (
                    existing
                    and existing.model_dump(mode="json")
                    != capability.model_dump(mode="json")
                ):
                    raise ValueError(
                        f"Conflicting definitions for capability '{capability.id}'."
                    )
                capabilities[capability.id] = capability

        self.registry = CapabilityRegistry(capabilities.values())
        self.registry.validate()

    def get_agent_bundle(self, agent_id: str) -> AgentBundle:
        """Return a previously validated bundle from the local catalogue."""
        try:
            return self._agents[agent_id][0]
        except KeyError as exc:
            raise ValueError(f"Unknown agent: {agent_id}") from exc

    def discover(self, query: str, *, limit: int = 5) -> DiscoveryResult:
        """Recommend existing agents or skills using explainable token overlap."""
        if not isinstance(query, str) or not query.strip():
            raise ValueError("A non-empty user need is required.")
        if limit < 1 or limit > 50:
            raise ValueError("limit must be between 1 and 50.")

        query_terms = _tokens(query)
        if not query_terms:
            raise ValueError("The request does not contain searchable terms.")

        agent_matches: list[DiscoveryMatch] = []
        for agent_id, (bundle, tags) in self._agents.items():
            agent = bundle.agent
            searchable = _tokens(" ".join([
                agent.name, agent.purpose, *agent.responsibilities, *agent.capability_ids,
            ]))
            matched = tuple(sorted(query_terms & (searchable | tags)))
            score = float(len(query_terms & searchable) * 2 + len(query_terms & tags) * 3)
            if score:
                agent_matches.append(DiscoveryMatch(
                    item_id=agent_id, name=agent.name, score=score,
                    matched_terms=matched, kind="agent",
                ))
        agent_matches.sort(key=lambda item: (-item.score, item.item_id))

        capability_matches: list[DiscoveryMatch] = []
        for capability in self.registry:
            searchable = _tokens(" ".join([
                capability.id, capability.name, capability.description,
                *capability.dependencies, *capability.required_permissions,
            ]))
            matched = tuple(sorted(query_terms & searchable))
            score = float(len(matched) * 2)
            if score:
                capability_matches.append(DiscoveryMatch(
                    item_id=capability.id, name=capability.name, score=score,
                    matched_terms=matched, kind="capability",
                ))
        capability_matches.sort(key=lambda item: (-item.score, item.item_id))

        best_agent = agent_matches[0] if agent_matches else None
        recommended_ids: list[str] = []
        for match in capability_matches:
            for resolved in self.registry.resolve_dependencies(match.item_id):
                if resolved.id not in recommended_ids:
                    recommended_ids.append(resolved.id)

        second_agent = agent_matches[1] if len(agent_matches) > 1 else None
        unambiguous_best = (
            best_agent is not None
            and best_agent.score >= 9
            and (
                second_agent is None
                or best_agent.score - second_agent.score >= 3
            )
        )
        if unambiguous_best and best_agent:
            strategy = "reuse"
            selected_agent_id = best_agent.item_id
            explanation = (
                f"Existing agent '{best_agent.name}' is the strongest match.",
                "Reuse is preferred over creating a duplicate agent.",
            )
        elif recommended_ids:
            strategy = "compose"
            selected_agent_id = None
            explanation = (
                "No single existing agent is an unambiguous match.",
                "Compose a proposed agent from the matching registered capabilities.",
            )
        else:
            strategy = "create"
            selected_agent_id = None
            explanation = (
                "No sufficiently relevant agent or registered capability was found.",
                ("A new capability may be needed; discovery does not create or import "
                 "one automatically."),
            )

        return DiscoveryResult(
            query=query.strip(),
            strategy=strategy,
            agent_matches=tuple(agent_matches[:limit]),
            capability_matches=tuple(capability_matches[:limit]),
            recommended_capability_ids=tuple(recommended_ids),
            selected_agent_id=selected_agent_id,
            explanation=explanation,
        )
