from pathlib import Path

import pytest

from god_framework.agent_lake import AgentLake
from god_framework.needs_analysis import analyze_user_needs

LIBRARY = Path(__file__).parents[1] / "library"


def test_email_need_recommends_communication_agent():
    result = analyze_user_needs(
        "Help me understand emails and write a reply",
        AgentLake(LIBRARY),
    )
    assert "communication-assistant" in result.recommended_agent_ids
    assert result.requires_user_review


def test_workflow_need_recommends_optimizer():
    result = analyze_user_needs(
        "Find repetitive steps and improve my workflow",
        AgentLake(LIBRARY),
    )
    assert "workflow-optimizer" in result.recommended_agent_ids


def test_analysis_explains_deterministic_limit():
    result = analyze_user_needs("Help me understand astronomy", AgentLake(LIBRARY))
    assert any("deterministic" in item for item in result.explanation)


def test_validation():
    lake = AgentLake(LIBRARY)
    with pytest.raises(ValueError):
        analyze_user_needs(" ", lake)
    with pytest.raises(ValueError):
        analyze_user_needs("email", lake, max_agents=4)
