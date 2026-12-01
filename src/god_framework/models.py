"""Versioned, provider-neutral data contracts for ecosystem configuration."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


Identifier = Annotated[str, Field(pattern=r"^[a-z][a-z0-9-]{1,62}$")]


SetupMode = Literal["express", "custom"]
CapabilityType = Literal["skill", "module", "workflow", "tool"]
RiskLevel = Literal["low", "medium", "high", "critical"]


class SourceMetadata(BaseModel):
    """Origin and licensing information for a reusable capability."""

    model_config = ConfigDict(extra="forbid")

    kind: str = Field(min_length=1, max_length=80)
    reference: str | None = Field(default=None, max_length=500)
    license: str = Field(min_length=1, max_length=120)
    attribution: str | None = Field(default=None, max_length=1000)


class CapabilityDefinition(BaseModel):
    """A reusable, auditable capability that can be assigned to agents."""

    model_config = ConfigDict(extra="forbid")

    id: Identifier
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(min_length=1, max_length=2000)
    version: str = Field(pattern=r"^\d+\.\d+\.\d+$")
    type: CapabilityType
    source: SourceMetadata
    dependencies: list[Identifier] = Field(default_factory=list)
    compatible_adapters: list[str] = Field(default_factory=list)
    required_permissions: list[str] = Field(default_factory=list)
    risk: RiskLevel = "low"
    validation_status: str = Field(
        default="unverified", pattern=r"^(unverified|validated|deprecated)$"
    )
    tests: list[str] = Field(default_factory=list)

    @field_validator("dependencies", "compatible_adapters", "required_permissions", "tests")
    @classmethod
    def reject_duplicate_values(cls, values: list[str]) -> list[str]:
        if len(values) != len(set(values)):
            raise ValueError("Duplicate values are not allowed.")
        return values


class AgentDefinition(BaseModel):
    """Portable definition of a specialist agent; no provider runtime is assumed."""

    model_config = ConfigDict(extra="forbid")

    id: Identifier
    name: str = Field(min_length=1, max_length=120)
    purpose: str = Field(min_length=1, max_length=1000)
    responsibilities: list[str] = Field(min_length=1)
    capability_ids: list[Identifier] = Field(default_factory=list)
    permissions: list[str] = Field(default_factory=list)
    memory_policy: str = Field(
        default="workspace", pattern=r"^(none|session|workspace|user-controlled)$"
    )
    version: str = Field(default="0.1.0", pattern=r"^\d+\.\d+\.\d+$")

    @field_validator("capability_ids", "permissions")
    @classmethod
    def reject_duplicate_agent_values(cls, values: list[str]) -> list[str]:
        if len(values) != len(set(values)):
            raise ValueError("Duplicate values are not allowed.")
        return values


class EcosystemConfig(BaseModel):
    """Portable configuration shared by Express and Custom Setup."""

    model_config = ConfigDict(extra="forbid")

    schema_version: str = Field(default="1.0.0", pattern=r"^\d+\.\d+\.\d+$")
    ecosystem_id: Identifier
    owner_id: Identifier
    workspace_id: Identifier
    setup_mode: SetupMode
    assistant_name: str = Field(min_length=1, max_length=120)
    agents: list[AgentDefinition] = Field(default_factory=list)
    capability_ids: list[Identifier] = Field(default_factory=list)
    imported_conversation_data: bool = False

    @field_validator("agents")
    @classmethod
    def unique_agent_ids(cls, agents: list[AgentDefinition]) -> list[AgentDefinition]:
        ids = [agent.id for agent in agents]
        if len(ids) != len(set(ids)):
            raise ValueError("Agent identifiers must be unique within an ecosystem.")
        return agents

    @field_validator("capability_ids")
    @classmethod
    def unique_capability_ids(cls, ids: list[str]) -> list[str]:
        if len(ids) != len(set(ids)):
            raise ValueError("Capability identifiers must be unique within an ecosystem.")
        return ids
