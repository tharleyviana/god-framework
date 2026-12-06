"""Context packages with explicit provenance and trust classification."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


TrustClassification = Literal[
    "user_provided",
    "trusted_system",
    "external_untrusted",
    "derived",
]


class ContextItem(BaseModel):
    """One context item with its own source and trust boundary."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    item_id: str = Field(min_length=1, max_length=128)
    content: str = Field(min_length=1, max_length=20_000)
    source_reference: str = Field(min_length=1, max_length=1000)
    trust_classification: TrustClassification


class ContextPackage(BaseModel):
    """A task-scoped context selection; it does not grant retrieval permissions."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    context_id: str = Field(min_length=1, max_length=128)
    task_id: str = Field(min_length=2, max_length=128)
    items: list[ContextItem] = Field(default_factory=list, max_length=500)
    excluded_items: list[str] = Field(default_factory=list, max_length=500)
    source_references: list[str] = Field(default_factory=list, max_length=500)
    trust_classification: TrustClassification

    @field_validator("excluded_items", "source_references")
    @classmethod
    def validate_unique_non_blank_references(cls, values: list[str]) -> list[str]:
        normalized = [value.strip() for value in values]
        if any(not value for value in normalized):
            raise ValueError("References must not be blank.")
        if len(normalized) != len(set(normalized)):
            raise ValueError("Duplicate references are not allowed.")
        return normalized
