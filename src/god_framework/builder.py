"""Approval-gated construction of portable agent proposals."""
from __future__ import annotations

import re
from dataclasses import dataclass
from collections.abc import Iterable

from pydantic import BaseModel, ConfigDict, Field

from god_framework.bundles import AgentBundle, validate_bundle
from god_framework.discovery import DiscoveryResult
from god_framework.models import AgentDefinition
from god_framework.registry import CapabilityRegistry


class AgentProposal(BaseModel):
    """A validated proposal that is not active until explicitly approved."""

    model_config = ConfigDict(extra="forbid")

    proposal_id: str
    status: str = Field(default="proposed", pattern=r"^proposed$")
    agent: AgentDefinition
    capability_ids: list[str]
    required_permissions: list[str]
    rationale: list[str]


@dataclass(frozen=True)
class AgentBuilder:
    """Build proposals from already registered, validated capabilities."""

    registry: CapabilityRegistry

    def propose(
        self,
        *,
        name: str,
        purpose: str,
        responsibilities: Iterable[str],
        capability_ids: Iterable[str],
        memory_policy: str = "session",
        rationale: Iterable[str] = (),
    ) -> AgentProposal:
        """Create a proposal; no capability is installed and no permission granted."""
        if not name.strip() or not purpose.strip():
            raise ValueError("Agent name and purpose are required.")
        selected = list(dict.fromkeys(capability_ids))
        if not selected:
            raise ValueError("At least one registered capability must be selected.")

        resolved = []
        for capability_id in selected:
            for capability in self.registry.resolve_dependencies(capability_id):
                if capability.id not in {item.id for item in resolved}:
                    resolved.append(capability)
        selected_ids = [item.id for item in resolved]
        required_permissions = sorted({
            permission
            for capability in resolved
            for permission in capability.required_permissions
        })
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        if len(slug) < 2:
            raise ValueError("Agent name must produce a valid identifier.")
        slug = slug[:63].rstrip("-")
        agent = AgentDefinition(
            id=slug,
            name=name.strip(),
            purpose=purpose.strip(),
            responsibilities=[item.strip() for item in responsibilities if item.strip()],
            capability_ids=selected_ids,
            permissions=required_permissions,
            memory_policy=memory_policy,
        )
        proposal = AgentProposal(
            proposal_id=f"proposal-{slug}",
            agent=agent,
            capability_ids=selected_ids,
            required_permissions=required_permissions,
            rationale=list(rationale),
        )
        return proposal

    def propose_from_discovery(
        self,
        discovery: DiscoveryResult,
        *,
        name: str,
        responsibilities: Iterable[str],
        memory_policy: str = "session",
    ) -> AgentProposal:
        """Compose from the discovery engine's recommended registered skills."""
        if discovery.strategy == "reuse" and discovery.selected_agent_id:
            raise ValueError(
                f"Discovery recommends reusing '{discovery.selected_agent_id}', "
                "not creating a duplicate."
            )
        if not discovery.recommended_capability_ids:
            raise ValueError("Discovery found no registered capabilities to compose.")
        return self.propose(
            name=name,
            purpose=discovery.query,
            responsibilities=responsibilities,
            capability_ids=discovery.recommended_capability_ids,
            memory_policy=memory_policy,
            rationale=discovery.explanation,
        )

    def approve(
        self,
        proposal: AgentProposal,
        *,
        approved_permissions: set[str],
    ) -> AgentBundle:
        """Finalize a portable bundle only after all permissions are approved."""
        if proposal.status != "proposed":
            raise ValueError("Only proposed agents can be approved.")
        required = set(proposal.required_permissions)
        if not required.issubset(approved_permissions):
            missing = sorted(required - approved_permissions)
            raise PermissionError(f"Permissions require explicit approval: {missing}")
        capabilities = [
            self.registry.get(capability_id)
            for capability_id in proposal.capability_ids
        ]
        bundle = validate_bundle({
            "bundle_version": "0.1.0",
            "agent": proposal.agent.model_dump(mode="json"),
            "capabilities": [item.model_dump(mode="json") for item in capabilities],
        })
        return bundle
