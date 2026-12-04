from fastapi.testclient import TestClient
from pwdlib import PasswordHash
from app.main import app

def test_auth(monkeypatch):
    monkeypatch.setenv("AUTH_SECRET", "a"*64)
    monkeypatch.setenv("ANALYST_USERNAME", "analyst")
    monkeypatch.setenv("ANALYST_PASSWORD_HASH", PasswordHash.recommended().hash("test-password-123"))
    client = TestClient(app)
    assert client.get("/api/v1/ledger").status_code == 401
    assert client.post("/api/v1/auth/login", json={"username":"analyst","password":"wrong"}).status_code == 401
    result = client.post("/api/v1/auth/login", json={"username":"analyst","password":"test-password-123"})
    assert result.status_code == 200
    assert client.get("/api/v1/auth/me",headers={"Authorization":"Bearer "+result.json()["access_token"]}).json()["role"] == "analyst"
