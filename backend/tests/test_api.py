from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["inference"] == "illustrative_rules_only"


def test_low_risk_demo():
    response = client.post("/api/v1/transactions/analyze", json={
        "amount": 25, "transaction_type": "PAYMENT", "hour_of_day": 12,
        "previous_transactions_24h": 1, "account_age_days": 200, "international": False,
    })
    assert response.status_code == 200
    body = response.json()
    assert body["risk_score"] == 0
    assert body["risk_level"] == "low"
    assert body["model_trained"] is False


def test_high_risk_demo():
    response = client.post("/api/v1/transactions/analyze", json={
        "amount": 25000, "transaction_type": "TRANSFER", "hour_of_day": 2,
        "previous_transactions_24h": 30, "account_age_days": 1, "international": True,
    })
    assert response.status_code == 200
    body = response.json()
    assert body["risk_score"] == 95
    assert body["recommended_action"] == "manual_review"
    assert len(body["factors"]) == 6


def test_rejects_invalid_input():
    response = client.post("/api/v1/transactions/analyze", json={
        "amount": -1, "transaction_type": "TRANSFER", "hour_of_day": 26,
        "previous_transactions_24h": 0, "account_age_days": 5,
    })
    assert response.status_code == 422


def test_demo_dataset_is_synthetic():
    response = client.get("/api/v1/transactions/demo")
    assert response.status_code == 200
    body = response.json()
    assert body["source"] == "hardcoded_synthetic_examples"
    assert len(body["items"]) == 4
