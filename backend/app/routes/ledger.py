from fastapi import APIRouter, Query
from app.schemas import TransactionInput
from app.services.transactions import record, recent

router = APIRouter(prefix="/api/v1/ledger", tags=["ledger"])

@router.post("")
def create(transaction: TransactionInput):
    return record(transaction)

@router.get("")
def list_records(limit: int = Query(100, ge=1, le=1000)):
    return recent(limit)
