from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.auth import require_analyst
from app.services import ml_monitor

router=APIRouter(prefix="/api/v1/ml-monitor",dependencies=[Depends(require_analyst)])
class Generate(BaseModel):
    profile:Literal["normal","stress","mixed"]="mixed"
class Review(BaseModel):
    status:Literal["cleared","suspected_fraud"]
@router.get("")
def snapshot():
    return ml_monitor.snapshot()
@router.post("/generate")
def generate(payload:Generate):
    try:
        return ml_monitor.record(payload.profile)
    except (OSError,ImportError,ValueError,RuntimeError,KeyError) as exc:
        raise HTTPException(503,"Local trained model unavailable") from exc
@router.patch("/{id}/review")
def review(id:int,payload:Review):
    if not ml_monitor.review(id,payload.status):
        raise HTTPException(409,"No pending suspected transaction")
    return {"status":payload.status}
