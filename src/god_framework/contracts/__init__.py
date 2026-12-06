"""Provider-neutral foundation contracts for GOD Framework."""

from god_framework.contracts.approval import ApprovalRequest, ApprovalStatus
from god_framework.contracts.context import ContextItem, ContextPackage, TrustClassification
from god_framework.contracts.evaluation import (
    CriterionResult,
    EvaluationReport,
    EvaluationStatus,
)
from god_framework.contracts.evidence import EvidenceRecord, EvidenceStatus
from god_framework.contracts.task import TaskContract

__all__ = [
    "ApprovalRequest",
    "ApprovalStatus",
    "ContextItem",
    "ContextPackage",
    "CriterionResult",
    "EvaluationReport",
    "EvaluationStatus",
    "EvidenceRecord",
    "EvidenceStatus",
    "TaskContract",
    "TrustClassification",
]
