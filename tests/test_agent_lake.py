from pathlib import Path

import pytest

from god_framework.agent_lake import AgentLake, PersonalizedAgentEcosystem


LIBRARY = Path(__file__).parents[1] / "library"


def test_lake_exposes_shared_catalogue_without_selecting_agents():
    lake = AgentLake(LIBRARY)
    ecosystem = PersonalizedAgentEcosystem(user_id="user-a")

    assert len(lake.entries) == 3
    assert ecosystem.selected_agent_ids == set()
    assert ecosystem.list_selected(lake) == ()


def test_discovery_recommends_without_installing_or_selecting():
    lake = AgentLake(LIBRARY)
    ecosystem = PersonalizedAgentEcosystem(user_id="user-a")

    result = lake.discover("research and analysis using reliable sources")

    assert result.strategy == "reuse"
    assert result.selected_agent_id == "research-analyst"
    assert ecosystem.selected_agent_ids == set()


def test_selection_requires_explicit_user_approval():
    lake = AgentLake(LIBRARY)
    ecosystem = PersonalizedAgentEcosystem(user_id="user-a")

    with pytest.raises(PermissionError):
        ecosystem.select(lake, "research-analyst", user_approved=False)

    assert ecosystem.selected_agent_ids == set()


def test_user_can_select_only_an_existing_lake_bundle():
    lake = AgentLake(LIBRARY)
    ecosystem = PersonalizedAgentEcosystem(user_id="user-a")

    ecosystem.select(lake, "research-analyst", user_approved=True)

    assert [item.agent_id for item in ecosystem.list_selected(lake)] == [
        "research-analyst"
    ]
    assert len(lake.entries) == 3


def test_unknown_agent_cannot_be_added_to_user_ecosystem():
    lake = AgentLake(LIBRARY)
    ecosystem = PersonalizedAgentEcosystem(user_id="user-a")

    with pytest.raises(ValueError, match="Unknown agent"):
        ecosystem.select(lake, "not-in-the-lake", user_approved=True)


def test_users_have_independent_selected_agent_sets():
    lake = AgentLake(LIBRARY)
    first = PersonalizedAgentEcosystem(user_id="user-a")
    second = PersonalizedAgentEcosystem(user_id="user-b")

    first.select(lake, "writing-assistant", user_approved=True)

    assert first.selected_agent_ids == {"writing-assistant"}
    assert second.selected_agent_ids == set()
