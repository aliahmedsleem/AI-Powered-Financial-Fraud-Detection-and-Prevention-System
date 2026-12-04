"""API contracts for research demonstration transactions."""
from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class TransactionType(str, Enum):
    payment = "PAYMENT"
    transfer = "TRANSFER"
    cash_out = "CASH_OUT"
    debit = "DEBIT"
    cash_in = "CASH_IN"


class TransactionInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    amount: float = Field(ge=0, le=1_000_000_000)
    transaction_type: TransactionType
    hour_of_day: int = Field(ge=0, le=23)
    previous_transactions_24h: int = Field(ge=0, le=100_000)
    account_age_days: int = Field(ge=0, le=100_000)
    international: bool = False


class RiskFactor(BaseModel):
    code: str
    description: str
    points: int


class AnalysisResult(BaseModel):
    risk_score: int = Field(ge=0, le=100)
    risk_level: str
    recommended_action: str
    method: str
    model_trained: bool
    factors: list[RiskFactor]
    generated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
