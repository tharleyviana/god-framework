from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from god_framework.contracts import (
    ApprovalRequest,
    ContextItem,
    ContextPackage,
    CriterionResult,
    EvaluationReport,
    EvidenceRecord,
    TaskContract,
)


def valid_task_data():
    return {
        "task_id": "task-001",
        "objective": "Produce a concise, source-grounded report.",
        "required_outputs": ["report"],
        "completion_criteria": ["Every material claim has supporting evidence."],
    }


def valid_approval_data():
    return {
        "approval_id": "approval-001",
        "action_id": "send-report",
        "action_digest": "sha256:" + "a" * 64,
        "requester_id": "agent-001",
        "required_authority": "workspace_owner",
        "risk_level": "high",
    }


def test_task_contract_validates_and_round_trips():
    task = TaskContract.model_validate(valid_task_data())
    restored = TaskContract.model_validate_json(task.model_dump_json())
    assert restored == task


def test_task_contract_rejects_missing_required_fields_and_unknown_fields():
    with pytest.raises(ValidationError):
        TaskContract(task_id="task-001", objective="Missing outputs and criteria")
    with pytest.raises(ValidationError):
        TaskContract(**valid_task_data(), unexpected="not-allowed")


def test_task_contract_rejects_blank_and_duplicate_list_entries():
    data = valid_task_data()
    data["required_outputs"] = ["report", "report"]
    with pytest.raises(ValidationError):
        TaskContract(**data)


def test_context_package_requires_explicit_trust_classification():
    item = ContextItem(
        item_id="context-item-1",
        content="User-provided source text",
        source_reference="conversation:message-1",
        trust_classification="user_provided",
    )
    package = ContextPackage(
        context_id="context-001",
        task_id="task-001",
        items=[item],
        source_references=["conversation:message-1"],
        trust_classification="user_provided",
    )
    assert package.items[0].trust_classification == "user_provided"
    with pytest.raises(ValidationError):
        ContextPackage(
            context_id="context-002",
            task_id="task-001",
            trust_classification="implicitly_trusted",
        )


def test_context_package_rejects_unknown_fields():
    with pytest.raises(ValidationError):
        ContextPackage(
            context_id="context-001",
            task_id="task-001",
            trust_classification="derived",
            hidden_permission="read:anything",
        )


def test_evidence_record_requires_source_and_valid_status():
    with pytest.raises(ValidationError):
        EvidenceRecord(evidence_id="e-1", claim="A claim")
    with pytest.raises(ValidationError):
        EvidenceRecord(
            evidence_id="e-1",
            claim="A claim",
            source_reference="source:1",
            status="probably_true",
        )
    record = EvidenceRecord(
        evidence_id="e-1",
        claim="A claim",
        source_reference="source:1",
    )
    assert record.status == "not_assessed"


def test_evaluation_report_requires_task_status_and_criteria():
    report = EvaluationReport(
        evaluation_id="eval-001",
        task_id="task-001",
        status="passed_with_warnings",
        criteria_results=[
            CriterionResult(criterion="Evidence coverage", passed=True)
        ],
        evidence_references=["e-1"],
        warnings=["One secondary source was unavailable."],
        evaluated_at=datetime.now(timezone.utc),
    )
    restored = EvaluationReport.model_validate_json(report.model_dump_json())
    assert restored == report
    with pytest.raises(ValidationError):
        EvaluationReport(
            evaluation_id="eval-002",
            task_id="task-001",
            status="unknown",
            criteria_results=[],
            evaluated_at=datetime.now(timezone.utc),
        )


def test_approval_request_validates_digest_authority_and_risk():
    approval = ApprovalRequest(**valid_approval_data())
    assert approval.status == "pending"
    with pytest.raises(ValidationError):
        ApprovalRequest(**{**valid_approval_data(), "action_digest": "not-a-digest"})
    with pytest.raises(ValidationError):
        ApprovalRequest(**{**valid_approval_data(), "risk_level": "extreme"})


def test_approval_state_machine_allows_only_explicit_transitions():
    approval = ApprovalRequest(**valid_approval_data())
    approved = approval.transition("approved")
    assert approved.status == "approved"
    assert approval.status == "pending"
    revoked = approved.transition("revoked")
    assert revoked.status == "revoked"
    with pytest.raises(ValueError, match="Invalid approval transition"):
        revoked.transition("approved")
    with pytest.raises(ValueError, match="Invalid approval transition"):
        approval.transition("revoked").transition("approved")


def test_approval_expiry_requires_timezone_aware_values():
    with pytest.raises(ValidationError):
        ApprovalRequest(**{**valid_approval_data(), "expires_at": "2026-12-07T10:00:00"})
    approval = ApprovalRequest(
        **{
            **valid_approval_data(),
            "expires_at": datetime(2026, 12, 7, 10, tzinfo=timezone.utc),
        }
    )
    assert approval.is_expired(datetime(2026, 12, 7, 11, tzinfo=timezone.utc))
    with pytest.raises(ValueError, match="timezone-aware"):
        approval.is_expired(datetime(2026, 12, 7, 11))
