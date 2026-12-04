from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from app.auth import require_analyst
from app.models import FraudAlert
from app.services import transactions

router = APIRouter(prefix="/api/v1/alerts", tags=["alerts"], dependencies=[Depends(require_analyst)])

@router.get("")
def list_alerts(unread: bool = False, limit: int = Query(100, ge=1, le=200)):
    with transactions.Session() as session:
        query = select(FraudAlert)
        if unread:
            query = query.where(FraudAlert.acknowledged.is_(False))
        rows = session.scalars(query.order_by(FraudAlert.id.desc()).limit(limit))
        count = session.scalar(select(func.count()).select_from(FraudAlert).where(FraudAlert.acknowledged.is_(False)))
        return {"unread_count": count, "items": [{"id": r.id, "transaction_id": r.transaction_id, "risk_score": r.risk_score, "created_at": r.created_at, "acknowledged": r.acknowledged} for r in rows]}

@router.patch("/{alert_id}/acknowledge")
def acknowledge(alert_id: int):
    with transactions.Session.begin() as session:
        row = session.get(FraudAlert, alert_id)
        if row is None:
            raise HTTPException(404, "Alert not found")
        row.acknowledged = True
        return {"id": alert_id, "acknowledged": True}
