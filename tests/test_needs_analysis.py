from pathlib import Path
import pytest
from god_framework.agent_lake import AgentLake
from god_framework.needs_analysis import analyze_user_needs
LIBRARY=Path(__file__).parents[1]/"library"
def test_email_need_recommends_communication_agent():
 r=analyze_user_needs("Help me understand emails and write a reply",AgentLake(LIBRARY))
 assert "communication-assistant" in r.recommended_agent_ids
 assert r.requires_user_review
def test_workflow_need_recommends_optimizer():
 r=analyze_user_needs("Find repetitive steps and improve my workflow",AgentLake(LIBRARY))
 assert "workflow-optimizer" in r.recommended_agent_ids
def test_analysis_explains_deterministic_limit():
 r=analyze_user_needs("Help me understand astronomy",AgentLake(LIBRARY))
 assert any("deterministic" in x for x in r.explanation)
def test_validation():
 with pytest.raises(ValueError): analyze_user_needs(" ",AgentLake(LIBRARY))
 with pytest.raises(ValueError): analyze_user_needs("email",AgentLake(LIBRARY),max_agents=4)
