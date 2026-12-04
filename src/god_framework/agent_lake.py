"""Shared agent catalogue and explicitly curated per-user ecosystems.

The Agent Lake is a discovery source, not an installation or execution target.
A user's ecosystem contains only assets explicitly selected by that user.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from god_framework.discovery import DiscoveryEngine, DiscoveryResult
from god_framework.bundles import AgentBundle


@dataclass(frozen=True)
class AgentLakeEntry:
    """Public catalogue metadata for one validated agent bundle."""

    agent_id: str
    name: str
    purpose: str
    routing_tags: tuple[str, ...]
    version: str


class AgentLake:
    """Read-only shared pool of validated agents available for discovery."""

    def __init__(self, library_root: str | Path) -> None:
        self.library_root = Path(library_root)
        self._discovery = DiscoveryEngine(self.library_root)
        entries: list[AgentLakeEntry] = []
        for agent_id, (bundle, tags) in self._discovery._agents.items():
            entries.append(
                AgentLakeEntry(
                    agent_id=agent_id,
                    name=bundle.agent.name,
                    purpose=bundle.agent.purpose,
                    routing_tags=tuple(sorted(tags)),
                    version=bundle.agent.version,
                )
            )
        self._entries = tuple(sorted(entries, key=lambda item: item.agent_id))

    @property
    def entries(self) -> tuple[AgentLakeEntry, ...]:
        """Return catalogue metadata without installing or activating assets."""
        return self._entries

    def discover(self, user_need: str, *, limit: int = 5) -> DiscoveryResult:
        """Recommend assets from the lake; never changes a user's ecosystem."""
        return self._discovery.discover(user_need, limit=limit)

    def get_bundle(self, agent_id: str) -> AgentBundle:
        """Return a validated bundle for review or explicit user selection."""
        return self._discovery.get_agent_bundle(agent_id)


@dataclass
class PersonalizedAgentEcosystem:
    """In-memory record of agents explicitly selected by one user.

    Selection is intentionally separate from runtime activation. This class
    does not install dependencies, grant permissions, or execute agents.
    """

    user_id: str
    selected_agent_ids: set[str] = field(default_factory=set)

    def __post_init__(self) -> None:
        if not isinstance(self.user_id, str) or not self.user_id.strip():
            raise ValueError("user_id must be a non-empty string.")

    def select(self, lake: AgentLake, agent_id: str, *, user_approved: bool) -> None:
        """Add one lake agent only after explicit user approval."""
        if not user_approved:
            raise PermissionError("Explicit user approval is required.")
        lake.get_bundle(agent_id)  # Validate that the asset exists in this lake.
        self.selected_agent_ids.add(agent_id)

    def deselect(self, agent_id: str) -> None:
        """Remove an agent from this user's selected ecosystem."""
        self.selected_agent_ids.discard(agent_id)

    def list_selected(self, lake: AgentLake) -> tuple[AgentLakeEntry, ...]:
        """Return only selected agents, in stable order."""
        selected = set(self.selected_agent_ids)
        return tuple(entry for entry in lake.entries if entry.agent_id in selected)
