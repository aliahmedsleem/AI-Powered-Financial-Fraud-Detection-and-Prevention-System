from fastapi import APIRouter, Query, Depends
from app.schemas import TransactionInput
from app.services.transactions import record, recent

from app.auth import require_analyst

router = APIRouter(prefix="/api/v1/ledger", tags=["ledger"], dependencies=[Depends(require_analyst)])

@router.post("")
def create(transaction: TransactionInput):
    return record(transaction)

@router.get("")
def list_records(limit: int = Query(100, ge=1, le=1000)):
    return recent(limit)

from typing import Literal
from pydantic import BaseModel
from fastapi import HTTPException
from app.services.transactions import review

class ReviewInput(BaseModel):
    status: Literal["cleared", "suspected_fraud"]

@router.patch("/{record_id}/review")
def review_record(record_id: int, payload: ReviewInput):
    result = review(record_id, payload.status)
    if result == "missing":
        raise HTTPException(404, "Transaction not found")
    if result == "conflict":
        raise HTTPException(409, "Transaction already reviewed")
    return {"id": record_id, "review_status": payload.status}
