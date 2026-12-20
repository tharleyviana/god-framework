"""Contracts describing task intent and completion requirements."""

from pydantic import BaseModel, ConfigDict, Field, field_validator


class TaskContract(BaseModel):
    """A structured, provider-neutral statement of a task's intended outcome."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    task_id: str = Field(min_length=2, max_length=128, pattern=r"^[a-zA-Z0-9][a-zA-Z0-9._:-]*$")
    objective: str = Field(min_length=1, max_length=4000)
    audience: str | None = Field(default=None, max_length=500)
    required_outputs: list[str] = Field(min_length=1, max_length=50)
    constraints: list[str] = Field(default_factory=list, max_length=100)
    source_requirements: list[str] = Field(default_factory=list, max_length=50)
    completion_criteria: list[str] = Field(min_length=1, max_length=50)

    @field_validator(
        "required_outputs", "constraints", "source_requirements", "completion_criteria"
    )
    @classmethod
    def validate_non_blank_unique_items(cls, values: list[str]) -> list[str]:
        normalized = [value.strip() for value in values]
        if any(not value for value in normalized):
            raise ValueError("List entries must not be blank.")
        if len(normalized) != len(set(normalized)):
            raise ValueError("Duplicate entries are not allowed.")
        return normalized
