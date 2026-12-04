from sqlalchemy import String, Float, Integer, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.db import Base

class TransactionRecord(Base):
    __tablename__ = "transactions"
    id: Mapped[int] = mapped_column(primary_key=True)
    amount: Mapped[float] = mapped_column(Float)
    payload: Mapped[dict] = mapped_column(JSON)
    analysis: Mapped[dict] = mapped_column(JSON)
    review_status: Mapped[str] = mapped_column(String(24), default="pending")

class FraudAlert(Base):
    __tablename__ = "fraud_alerts"
    id: Mapped[int] = mapped_column(primary_key=True)
    transaction_id: Mapped[int] = mapped_column(Integer, unique=True, index=True)
    risk_score: Mapped[float] = mapped_column(Float)
    created_at: Mapped[str] = mapped_column(String(64))
    acknowledged: Mapped[bool] = mapped_column(default=False)

class MLTransaction(Base):
    __tablename__ = "ml_transactions"
    id: Mapped[int] = mapped_column(primary_key=True)
    features: Mapped[dict] = mapped_column(JSON)
    prediction: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(String(64))
    suspected: Mapped[bool] = mapped_column(index=True)
    review_status: Mapped[str] = mapped_column(String(24), default="pending")
