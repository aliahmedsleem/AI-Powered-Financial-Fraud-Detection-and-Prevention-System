from fastapi import APIRouter, Depends
from app.auth import LoginInput, login, require_analyst
router = APIRouter(prefix="/api/v1/auth", tags=["authentication"])

@router.post("/login")
def authenticate(payload: LoginInput):
    return login(payload)

@router.get("/me")
def me(claims=Depends(require_analyst)):
    return {"username": claims["sub"], "role": claims["role"]}
