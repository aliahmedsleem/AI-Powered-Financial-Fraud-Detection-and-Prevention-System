from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from app.auth import require_analyst
from app.ml.inference import predict, SCHEMAS

router=APIRouter(prefix="/api/v1/inference",dependencies=[Depends(require_analyst)])
class Input(BaseModel):
    dataset: Literal["creditcard","paysim"]
    features: dict[str,float]

@router.get("/schemas")
def schemas():
    return SCHEMAS

@router.post("/predict")
def run(payload:Input):
    try:
        return predict(payload.dataset,payload.features)
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc
    except (OSError,ImportError,KeyError,RuntimeError) as exc:
        raise HTTPException(503,"Local trained model unavailable or invalid") from exc

@router.post("/explain")
def explain_prediction(payload:Input):
    from app.ml.shap_inference import explain
    try:
        return explain(payload.dataset,payload.features)
    except ValueError as exc:
        raise HTTPException(422,"Invalid features or explanation input") from exc
    except (OSError,ImportError,KeyError,RuntimeError) as exc:
        raise HTTPException(503,"Local model or SHAP explanation unavailable") from exc
