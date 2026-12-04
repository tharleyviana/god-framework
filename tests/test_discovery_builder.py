from pathlib import Path

import pytest

from god_framework.builder import AgentBuilder
from god_framework.discovery import DiscoveryEngine
from god_framework.registry import CapabilityRegistry


LIBRARY = Path(__file__).parents[1] / "library"


def test_discovery_reuses_existing_research_agent():
    result = DiscoveryEngine(LIBRARY).discover(
        "research and analysis using reliable sources"
    )
    assert result.strategy == "reuse"
    assert result.selected_agent_id == "research-analyst"


def test_discovery_reuses_specific_writing_agent():
    result = DiscoveryEngine(LIBRARY).discover(
        "draft and revise user-requested writing while preserving intent "
        "factual accuracy and audience fit"
    )
    assert result.strategy == "reuse"
    assert result.selected_agent_id == "writing-assistant"


def test_discovery_composes_registered_skills_for_mixed_need():
    result = DiscoveryEngine(LIBRARY).discover(
        "research writing sources and communication"
    )
    assert result.strategy == "compose"
    assert "structured-research" in result.recommended_capability_ids
    assert "writing-quality" in result.recommended_capability_ids


def test_discovery_does_not_claim_new_capability_exists():
    result = DiscoveryEngine(LIBRARY).discover(
        "quantum telemetry satellite image segmentation"
    )
    assert result.strategy == "create"
    assert result.recommended_capability_ids == ()


def test_builder_proposes_but_does_not_approve_or_activate():
    engine = DiscoveryEngine(LIBRARY)
    result = engine.discover("research writing sources communication")
    builder = AgentBuilder(engine.registry)
    proposal = builder.propose_from_discovery(
        result,
        name="Research Writing Specialist",
        responsibilities=["Research evidence", "Draft a sourced report"],
    )
    assert proposal.status == "proposed"
    assert set(proposal.capability_ids) == {
        "structured-research", "writing-quality"
    }


def test_builder_requires_permission_approval():
    engine = DiscoveryEngine(LIBRARY)
    builder = AgentBuilder(engine.registry)
    proposal = builder.propose(
        name="Research Helper",
        purpose="Research supplied sources",
        responsibilities=["Review sources"],
        capability_ids=["structured-research"],
    )
    with pytest.raises(PermissionError, match="explicit approval"):
        builder.approve(proposal, approved_permissions=set())
    bundle = builder.approve(
        proposal, approved_permissions={"read:provided_sources"}
    )
    assert bundle.agent.id == "research-helper"
    assert bundle.agent.capability_ids == ["structured-research"]


def test_builder_rejects_unregistered_capability():
    builder = AgentBuilder(CapabilityRegistry())
    with pytest.raises(ValueError, match="Unknown capability"):
        builder.propose(
            name="Unknown",
            purpose="Do something",
            responsibilities=["Do it"],
            capability_ids=["not-registered"],
        )


def test_builder_rejects_empty_responsibilities():
    engine = DiscoveryEngine(LIBRARY)
    with pytest.raises(ValueError):
        AgentBuilder(engine.registry).propose(
            name="Empty Agent",
            purpose="A valid purpose",
            responsibilities=[],
            capability_ids=["structured-research"],
        )


def test_builder_will_not_duplicate_existing_best_match():
    engine = DiscoveryEngine(LIBRARY)
    result = engine.discover("research and analysis using reliable sources")
    with pytest.raises(ValueError, match="reusing"):
        AgentBuilder(engine.registry).propose_from_discovery(
            result, name="Another Research Agent", responsibilities=["Research"]
        )
