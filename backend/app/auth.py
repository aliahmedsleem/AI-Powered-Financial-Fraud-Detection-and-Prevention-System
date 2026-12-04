"""Local research authentication; configure secrets before starting."""
import os
import secrets
from datetime import datetime, timedelta, timezone
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from pwdlib import PasswordHash

bearer = HTTPBearer(auto_error=False)
hasher = PasswordHash.recommended()

class LoginInput(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=256)

def secret():
    value = os.getenv("AUTH_SECRET", "")
    if len(value) < 32:
        raise HTTPException(503, "Authentication is not configured")
    return value

def login(payload: LoginInput):
    key = secret()
    username = os.getenv("ANALYST_USERNAME", "analyst")
    password_hash = os.getenv("ANALYST_PASSWORD_HASH", "")
    if not password_hash:
        raise HTTPException(503, "Analyst account is not configured")
    try:
        valid = hasher.verify(payload.password, password_hash)
    except Exception:
        valid = False
    if not valid or not secrets.compare_digest(payload.username.encode(), username.encode()):
        raise HTTPException(401, "Invalid credentials")
    token = jwt.encode({"sub": username, "role": "analyst", "exp": datetime.now(timezone.utc)+timedelta(hours=1)}, key, algorithm="HS256")
    return {"access_token": token, "token_type": "bearer", "role": "analyst"}

def require_analyst(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)):
    key = secret()
    if not credentials:
        raise HTTPException(401, "Authentication required")
    try:
        claims = jwt.decode(credentials.credentials, key, algorithms=["HS256"], options={"require":["exp","sub","role"]})
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid or expired session")
    if claims["role"] != "analyst" or claims["sub"] != os.getenv("ANALYST_USERNAME","analyst"):
        raise HTTPException(403, "Access denied")
    return claims
