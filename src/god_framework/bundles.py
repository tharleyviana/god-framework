"""Portable import/export for reviewed agent and skill bundles."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from god_framework.models import AgentDefinition, CapabilityDefinition
from god_framework.registry import CapabilityRegistry


class AgentBundle(BaseModel):
    """A self-contained, provider-neutral agent package."""

    model_config = ConfigDict(extra="forbid")

    bundle_version: str = Field(pattern=r"^\\d+\\.\\d+\\.\\d+$")
    agent: AgentDefinition
    capabilities: list[CapabilityDefinition] = Field(default_factory=list)


class BundleError(ValueError):
    """Raised when a bundle is malformed or internally inconsistent."""


def validate_bundle(data: dict[str, Any]) -> AgentBundle:
    """Validate a bundle and all agent-to-capability references."""
    try:
        bundle = AgentBundle.model_validate(data)
        registry = CapabilityRegistry(bundle.capabilities)
        registry.validate()
        registry.validate_agent(bundle.agent)
        return bundle
    except (ValidationError, ValueError) as exc:
        raise BundleError(str(exc)) from exc


def import_bundle(path: str | Path) -> AgentBundle:
    """Load a user-selected JSON bundle; no code is executed during import."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise BundleError(f"Unable to read bundle: {exc}") from exc
    if not isinstance(data, dict):
        raise BundleError("Bundle root must be a JSON object.")
    return validate_bundle(data)


def export_bundle(bundle: AgentBundle, path: str | Path) -> Path:
    """Write a validated bundle as portable UTF-8 JSON."""
    validated = validate_bundle(bundle.model_dump(mode="json"))
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(validated.model_dump(mode="json"), indent=2, ensure_ascii=False) + "\\n",
        encoding="utf-8",
    )
    return destination
