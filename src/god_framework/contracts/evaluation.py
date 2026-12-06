"""Structured output-evaluation reports."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


EvaluationStatus = Literal["passed", "passed_with_warnings", "needs_review", "failed"]


class CriterionResult(BaseModel):
    """Outcome for one declared completion or quality criterion."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    criterion: str = Field(min_length=1, max_length=1000)
    passed: bool
    explanation: str | None = Field(default=None, max_length=4000)


class EvaluationReport(BaseModel):
    """Machine-readable evaluation result linked to a task and its evidence."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    evaluation_id: str = Field(min_length=1, max_length=128)
    task_id: str = Field(min_length=2, max_length=128)
    status: EvaluationStatus
    criteria_results: list[CriterionResult] = Field(min_length=1, max_length=100)
    evidence_references: list[str] = Field(default_factory=list, max_length=500)
    warnings: list[str] = Field(default_factory=list, max_length=100)
    evaluated_at: datetime
