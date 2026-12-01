import pytest

from god_framework.models import AgentDefinition, EcosystemConfig, SetupMode
from god_framework.registry import CapabilityRegistry, RegistryError


def test_registry_resolves_dependencies_in_order(capability_factory):
    registry = CapabilityRegistry(
        [
            capability_factory("base-parser"),
            capability_factory("web-research", ["base-parser"]),
            capability_factory("report-writer", ["web-research"]),
        ]
    )
    resolved = registry.resolve_dependencies("report-writer")
    assert [item.id for item in resolved] == [
        "base-parser",
        "web-research",
        "report-writer",
    ]


def test_registry_rejects_missing_dependency(capability_factory):
    registry = CapabilityRegistry([capability_factory("web-research", ["missing-skill"])])
    with pytest.raises(RegistryError, match="missing"):
        registry.validate()


def test_registry_rejects_dependency_cycles(capability_factory):
    registry = CapabilityRegistry(
        [
            capability_factory("skill-alpha", ["skill-beta"]),
            capability_factory("skill-beta", ["skill-alpha"]),
        ]
    )
    with pytest.raises(RegistryError, match="cycle"):
        registry.validate()


def test_registry_rejects_duplicate_ids(capability_factory):
    with pytest.raises(RegistryError, match="already exists"):
        CapabilityRegistry(
            [capability_factory("web-research"), capability_factory("web-research")]
        )


def test_ecosystem_references_must_exist(capability_factory):
    registry = CapabilityRegistry([capability_factory("web-search")])
    ecosystem = EcosystemConfig(
        ecosystem_id="personal-ecosystem",
        owner_id="owner-one",
        workspace_id="workspace-one",
        setup_mode=SetupMode.EXPRESS,
        assistant_name="GOD",
        capability_ids=["web-search"],
        agents=[
            AgentDefinition(
                id="research-agent",
                name="Research",
                purpose="Research tasks",
                responsibilities=["Research"],
                capability_ids=["unknown-skill"],
            )
        ],
    )
    with pytest.raises(RegistryError, match="Unknown capability"):
        registry.validate_ecosystem(ecosystem)


def test_registry_round_trip(capability_factory):
    registry = CapabilityRegistry([capability_factory("web-search")])
    restored = CapabilityRegistry.from_dict(registry.to_dict())
    assert restored.get("web-search").name == "Web Search"
