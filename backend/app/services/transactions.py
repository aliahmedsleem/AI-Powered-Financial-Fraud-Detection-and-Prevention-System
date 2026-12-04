from app.db import Session, Base, engine
from app.models import TransactionRecord, FraudAlert
from app.risk import analyze
from app.schemas import TransactionInput

def initialize():
    Base.metadata.create_all(engine)

def record(transaction: TransactionInput):
    result = analyze(transaction)
    with Session.begin() as session:
        row = TransactionRecord(amount=transaction.amount, payload=transaction.model_dump(mode="json"), analysis=result.model_dump(mode="json"))
        session.add(row)
        session.flush()
        if result.risk_level == "high":
            session.add(FraudAlert(transaction_id=row.id, risk_score=result.risk_score, created_at=str(result.generated_at)))
        return {"id": row.id, "analysis": row.analysis}

def recent(limit: int = 100):
    from sqlalchemy import select
    with Session() as session:
        rows = session.scalars(select(TransactionRecord).order_by(TransactionRecord.id.desc()).limit(limit))
        return [{"id": r.id, "transaction": r.payload, "analysis": r.analysis, "review_status": r.review_status} for r in rows]

def review(record_id: int, status: str):
    from sqlalchemy import update
    with Session.begin() as session:
        result = session.execute(update(TransactionRecord).where(TransactionRecord.id == record_id, TransactionRecord.review_status == "pending").values(review_status=status))
        if result.rowcount == 1:
            return "updated"
        return "conflict" if session.get(TransactionRecord, record_id) else "missing"
