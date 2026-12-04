from fastapi import APIRouter, Depends
from app.auth import require_analyst
from app.ml.registry import registry
router = APIRouter(prefix="/api/v1/models", tags=["models"], dependencies=[Depends(require_analyst)])

@router.get("")
def list_models():
    return registry()
