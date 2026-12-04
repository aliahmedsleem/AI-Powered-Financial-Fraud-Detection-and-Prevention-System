from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.main import app
from app.auth import require_analyst
from app.services import transactions

def test_alert_lifecycle(monkeypatch):
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    monkeypatch.setattr(transactions, "engine", engine)
    monkeypatch.setattr(transactions, "Session", sessionmaker(bind=engine))
    app.dependency_overrides[require_analyst] = lambda: {"role":"analyst"}
    try:
        with TestClient(app) as client:
            assert client.post("/api/v1/simulator/generate",json={"profile":"normal"}).status_code == 200
            assert client.get("/api/v1/alerts").json()["unread_count"] == 0
            record = client.post("/api/v1/simulator/generate",json={"profile":"stress"}).json()
            alerts = client.get("/api/v1/alerts?unread=true").json()
            assert alerts["unread_count"] == 1
            alert = alerts["items"][0]
            assert alert["transaction_id"] == record["id"]
            assert client.patch(f"/api/v1/alerts/{alert['id']}/acknowledge").status_code == 200
            assert client.get("/api/v1/alerts?unread=true").json()["items"] == []
            assert client.get("/api/v1/alerts").json()["items"][0]["acknowledged"]
    finally:
        app.dependency_overrides.pop(require_analyst,None)
        engine.dispose()
