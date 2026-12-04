"""HTTP API for the financial fraud research prototype."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.risk import analyze
from app.schemas import AnalysisResult, TransactionInput

from contextlib import asynccontextmanager
from app.routes.ledger import router as ledger_router
from app.services.transactions import initialize

@asynccontextmanager
async def lifespan(app):
    initialize()
    yield

app = FastAPI(
    lifespan=lifespan,
    title="AI-Powered Financial Fraud Detection",
    version="0.1.0",
    description="Research prototype. Risk estimates are illustrative rules, not trained ML predictions.",
)

# Development origins only. Production must explicitly restrict origins.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST", "PATCH"],
    allow_headers=["Content-Type", "Authorization"],
)


@app.get("/api/v1/health")
def health() -> dict[str, str]:
    return {"status": "ok", "phase": "foundation", "inference": "illustrative_rules_only"}


@app.post("/api/v1/transactions/analyze", response_model=AnalysisResult)
def analyze_transaction(transaction: TransactionInput) -> AnalysisResult:
    return analyze(transaction)


@app.get("/api/v1/transactions/demo")
def demo_transactions() -> dict[str, object]:
    samples = [
        {"amount": 82.50, "transaction_type": "PAYMENT", "hour_of_day": 14, "previous_transactions_24h": 2, "account_age_days": 420, "international": False},
        {"amount": 5700, "transaction_type": "TRANSFER", "hour_of_day": 2, "previous_transactions_24h": 12, "account_age_days": 30, "international": False},
        {"amount": 18000, "transaction_type": "CASH_OUT", "hour_of_day": 3, "previous_transactions_24h": 27, "account_age_days": 2, "international": True},
        {"amount": 240, "transaction_type": "PAYMENT", "hour_of_day": 9, "previous_transactions_24h": 1, "account_age_days": 210, "international": False},
    ]
    return {
        "source": "hardcoded_synthetic_examples",
        "model_trained": False,
        "items": [
            {"transaction": data, "analysis": analyze(TransactionInput(**data)).model_dump(mode="json")}
            for data in samples
        ],
    }

app.include_router(ledger_router)

from app.routes.auth import router as auth_router
app.include_router(auth_router)

from app.routes.simulator import router as simulator_router
app.include_router(simulator_router)

from app.routes.alerts import router as alerts_router
app.include_router(alerts_router)

from app.routes.datasets import router as datasets_router
app.include_router(datasets_router)

from app.routes.models import router as models_router
app.include_router(models_router)

from app.routes.inference import router as inference_router
app.include_router(inference_router)

from app.routes.ml_monitor import router as ml_monitor_router
app.include_router(ml_monitor_router)
