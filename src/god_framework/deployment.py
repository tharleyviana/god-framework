"""Build and validate adapter-neutral deployment manifests."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field

from god_framework.bundles import AgentBundle, validate_bundle


class DeploymentManifest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    manifest_version: str = "1.0.0"
    target_adapter: str = Field(min_length=1, max_length=100)
    workspace_id: str = Field(min_length=1, max_length=100)
    bundle: dict[str, Any]
    requested_permissions: list[str] = Field(default_factory=list)
    deployment_status: str = "prepared_not_deployed"


def prepare_deployment(
    bundle: AgentBundle,
    *,
    target_adapter: str,
    workspace_id: str,
    approved_permissions: set[str] | None = None,
) -> DeploymentManifest:
    """Prepare a portable manifest; never installs or activates an agent."""
    validated = validate_bundle(bundle.model_dump(mode="json"))
    approved = approved_permissions or set()
    requested = set(validated.agent.permissions)
    if not requested.issubset(approved):
        missing = sorted(requested - approved)
        raise PermissionError(f"Permissions require explicit approval: {missing}")
    return DeploymentManifest(
        target_adapter=target_adapter,
        workspace_id=workspace_id,
        bundle=validated.model_dump(mode="json"),
        requested_permissions=sorted(requested),
    )
