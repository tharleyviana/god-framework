"""Explicit, action-bound human approval contracts and transitions."""

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


ApprovalStatus = Literal["pending", "approved", "rejected", "expired", "revoked"]
RiskLevel = Literal["low", "medium", "high", "critical"]

_ALLOWED_TRANSITIONS: dict[str, set[str]] = {
    "pending": {"approved", "rejected", "expired", "revoked"},
    "approved": {"revoked"},
    "rejected": set(),
    "expired": set(),
    "revoked": set(),
}


class ApprovalRequest(BaseModel):
    """Approval applies to one exact action digest, not a mutable description."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    approval_id: str = Field(min_length=1, max_length=128)
    action_id: str = Field(min_length=1, max_length=128)
    action_digest: str = Field(pattern=r"^sha256:[a-f0-9]{64}$")
    requester_id: str = Field(min_length=1, max_length=128)
    required_authority: str = Field(min_length=1, max_length=128)
    risk_level: RiskLevel
    status: ApprovalStatus = "pending"
    expires_at: datetime | None = None

    @model_validator(mode="after")
    def expiry_must_be_timezone_aware(self) -> "ApprovalRequest":
        if self.expires_at is not None and self.expires_at.tzinfo is None:
            raise ValueError("expires_at must include timezone information.")
        return self

    def transition(self, new_status: ApprovalStatus) -> "ApprovalRequest":
        """Return a validated copy after a permitted state transition.

        Expiry is explicit: callers decide when an approval has expired and
        request the transition. This method does not read the system clock.
        """
        if new_status not in _ALLOWED_TRANSITIONS[self.status]:
            raise ValueError(
                f"Invalid approval transition: {self.status} -> {new_status}."
            )
        updated = self.model_dump()
        updated["status"] = new_status
        return ApprovalRequest.model_validate(updated)

    def is_expired(self, now: datetime | None = None) -> bool:
        """Check expiry against an explicit timezone-aware timestamp."""
        if self.expires_at is None:
            return False
        comparison_time = now or datetime.now(timezone.utc)
        if comparison_time.tzinfo is None:
            raise ValueError("now must include timezone information.")
        return comparison_time >= self.expires_at
