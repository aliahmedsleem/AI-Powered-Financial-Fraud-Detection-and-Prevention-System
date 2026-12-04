from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.db import Base
from app.services import transactions

def test_save_and_review(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    monkeypatch.setattr(transactions, "engine", engine)
    monkeypatch.setattr(transactions, "Session", sessionmaker(bind=engine))
    from app.auth import require_analyst
    app.dependency_overrides[require_analyst] = lambda: {'role':'analyst'}
    try:
        run_ledger_checks()
    finally:
        app.dependency_overrides.pop(require_analyst, None)
        engine.dispose()

def run_ledger_checks():
    with TestClient(app) as client:
        payload = {"amount": 12000, "transaction_type": "TRANSFER", "hour_of_day": 2, "previous_transactions_24h": 30, "account_age_days": 1}
        response = client.post("/api/v1/ledger", json=payload)
        assert response.status_code == 200
        rid = response.json()["id"]
        assert client.get("/api/v1/ledger").json()[0]["id"] == rid
        assert client.patch(f"/api/v1/ledger/{rid}/review", json={"status":"cleared"}).status_code == 200
        assert client.get("/api/v1/ledger").json()[0]["review_status"] == "cleared"
        assert client.patch(f"/api/v1/ledger/{rid}/review", json={"status":"suspected_fraud"}).status_code == 409
        assert client.patch("/api/v1/ledger/999/review", json={"status":"cleared"}).status_code == 404
