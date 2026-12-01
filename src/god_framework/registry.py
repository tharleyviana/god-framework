"""In-memory capability registry with dependency and reference validation."""

from __future__ import annotations

from collections.abc import Iterable

from god_framework.models import AgentDefinition, CapabilityDefinition, EcosystemConfig


class RegistryError(ValueError):
    """Raised when a capability registry is inconsistent."""


class CapabilityRegistry:
    """Stores capability definitions and validates their dependency graph."""

    def __init__(self, capabilities: Iterable[CapabilityDefinition] = ()) -> None:
        self._items: dict[str, CapabilityDefinition] = {}
        for capability in capabilities:
            self.add(capability)

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self):
        return iter(self._items.values())

    def add(self, capability: CapabilityDefinition) -> None:
        if capability.id in self._items:
            raise RegistryError(f"Capability already exists: {capability.id}")
        self._items[capability.id] = capability

    def get(self, capability_id: str) -> CapabilityDefinition:
        try:
            return self._items[capability_id]
        except KeyError as exc:
            raise RegistryError(f"Unknown capability: {capability_id}") from exc

    def validate(self) -> None:
        """Ensure all dependencies exist and the dependency graph is acyclic."""
        for capability in self._items.values():
            for dependency in capability.dependencies:
                if dependency not in self._items:
                    raise RegistryError(
                        f"Capability '{capability.id}' depends on missing '{dependency}'."
                    )

        visiting: set[str] = set()
        visited: set[str] = set()

        def visit(capability_id: str) -> None:
            if capability_id in visiting:
                raise RegistryError(f"Dependency cycle detected at '{capability_id}'.")
            if capability_id in visited:
                return
            visiting.add(capability_id)
            for dependency in self._items[capability_id].dependencies:
                visit(dependency)
            visiting.remove(capability_id)
            visited.add(capability_id)

        for capability_id in self._items:
            visit(capability_id)

    def validate_agent(self, agent: AgentDefinition) -> None:
        for capability_id in agent.capability_ids:
            self.get(capability_id)

    def validate_ecosystem(self, ecosystem: EcosystemConfig) -> None:
        """Validate all capability references used by an ecosystem and its agents."""
        self.validate()
        for capability_id in ecosystem.capability_ids:
            self.get(capability_id)
        for agent in ecosystem.agents:
            self.validate_agent(agent)

    def resolve_dependencies(self, capability_id: str) -> list[CapabilityDefinition]:
        """Return dependencies before the requested capability, without duplicates."""
        self.validate()
        ordered: list[CapabilityDefinition] = []
        visited: set[str] = set()

        def visit(current_id: str) -> None:
            if current_id in visited:
                return
            visited.add(current_id)
            capability = self.get(current_id)
            for dependency in capability.dependencies:
                visit(dependency)
            ordered.append(capability)

        visit(capability_id)
        return ordered

    def to_dict(self) -> dict[str, dict]:
        return {
            capability_id: capability.model_dump(mode="json")
            for capability_id, capability in sorted(self._items.items())
        }

    @classmethod
    def from_dict(cls, data: dict[str, dict]) -> CapabilityRegistry:
        registry = cls(CapabilityDefinition.model_validate(item) for item in data.values())
        registry.validate()
        return registry
