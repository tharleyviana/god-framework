"""Portable foundations for the GOD Framework."""

from god_framework.models import AgentDefinition, CapabilityDefinition, EcosystemConfig
from god_framework.registry import CapabilityRegistry
from god_framework.ollama import OllamaAdapter

__all__ = [
    "AgentDefinition",
    "CapabilityDefinition",
    "CapabilityRegistry",
    "EcosystemConfig",
    "OllamaAdapter",
]

__version__ = "0.1.0"
