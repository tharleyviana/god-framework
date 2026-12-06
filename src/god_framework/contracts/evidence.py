"""Evidence records that distinguish citation from actual verification."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


EvidenceStatus = Literal[
    "verified",
    "partially_supported",
    "unsupported",
    "contradicted",
    "not_assessed",
]


class EvidenceRecord(BaseModel):
    """An auditable assessment of how a source supports a specific claim.

    The status is an assessment result, not a guarantee supplied by the presence
    of a citation. Producers must only use 'verified' after applying a real
    validation procedure appropriate to the claim.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    evidence_id: str = Field(min_length=1, max_length=128)
    claim: str = Field(min_length=1, max_length=4000)
    source_reference: str = Field(min_length=1, max_length=2000)
    supporting_excerpt: str | None = Field(default=None, max_length=8000)
    source_version: str | None = Field(default=None, max_length=256)
    status: EvidenceStatus = "not_assessed"
    assessed_at: datetime | None = None
