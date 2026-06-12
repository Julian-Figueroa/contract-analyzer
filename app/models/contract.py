from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict, Field


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ClauseRisk(BaseModel):
    clause_type: str
    excerpt: str
    risk_level: RiskLevel
    explanation: str


class ContractAnalysis(BaseModel):
    contract_type: str
    summary: str
    key_clauses: List[ClauseRisk]
    overall_risk: RiskLevel
    recommendations: List[str]


class SessionState(BaseModel):
    phone_number: str
    contract_text: Optional[str] = None
    analysis: Optional[ContractAnalysis] = None
    vectorstore: Optional[Any] = None
    messages: List[dict] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = ConfigDict(arbitrary_types_allowed=True)
