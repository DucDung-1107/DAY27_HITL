"""Pydantic audit model used by the HITL workflow."""

from datetime import datetime, timezone
from uuid import uuid4

from pydantic import BaseModel, Field


class AuditEntry(BaseModel):
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    event_id: str = Field(default_factory=lambda: str(uuid4()))
    customer_id: str
    agent_id: str = "churn-risk-agent-v1"
    action: str
    confidence: float = Field(ge=0, le=1)
    reasoning: str
    reviewer_id: str | None = None
    decision: str
    executed: bool = False
    final_action: str | None = None
