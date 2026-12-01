import pytest
from pydantic import ValidationError

from god_framework.models import (
    AgentDefinition,
    CapabilityDefinition,
    EcosystemConfig,
    SetupMode,
    SourceMetadata,
)


def test_capability_requires_provenance():
    with pytest.raises(ValidationError):
        CapabilityDefinition.model_validate(
            {
                "id": "research-skill",
                "name": "Research",
                "description": "Research capability",
                "version": "0.1.0",
                "type": "skill",
            }
        )


def test_express_and_custom_use_same_ecosystem_schema():
    base = {
        "ecosystem_id": "personal-ecosystem",
        "owner_id": "owner-one",
        "workspace_id": "workspace-one",
        "assistant_name": "GOD",
    }
    express = EcosystemConfig(**base, setup_mode=SetupMode.EXPRESS)
    custom = EcosystemConfig(**base, setup_mode=SetupMode.CUSTOM)
    assert express.schema_version == custom.schema_version == "1.0.0"


def test_agent_rejects_duplicate_capabilities():
    with pytest.raises(ValidationError):
        AgentDefinition(
            id="research-agent",
            name="Research",
            purpose="Research tasks",
            responsibilities=["Find and summarize information"],
            capability_ids=["web-search", "web-search"],
        )


def test_unknown_fields_are_rejected():
    with pytest.raises(ValidationError):
        SourceMetadata(kind="internal", license="Apache-2.0", secret="not-allowed")
