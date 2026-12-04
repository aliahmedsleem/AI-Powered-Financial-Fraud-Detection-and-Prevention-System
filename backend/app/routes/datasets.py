from typing import Literal
from fastapi import APIRouter, Depends
from app.auth import require_analyst
from app.ml.catalog import catalog, inspect_dataset
router = APIRouter(prefix="/api/v1/datasets", tags=["datasets"], dependencies=[Depends(require_analyst)])

@router.get("")
def list_datasets():
    return catalog()

@router.post("/{name}/inspect")
def inspect(name: Literal["creditcard","paysim"]):
    return inspect_dataset(name)
