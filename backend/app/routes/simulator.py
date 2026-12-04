from typing import Literal
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.auth import require_analyst
from app.services.simulator import simulate

router = APIRouter(prefix="/api/v1/simulator", tags=["simulation"], dependencies=[Depends(require_analyst)])

class SimulationInput(BaseModel):
    profile: Literal["mixed", "normal", "stress"] = "mixed"

@router.post("/generate")
def generate_transaction(payload: SimulationInput):
    return simulate(payload.profile)
