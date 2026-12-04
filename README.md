# AI-Powered Financial Fraud Detection and Prevention System

A web-based graduation research prototype for transaction risk monitoring, hybrid ML research, interpretable fraud signals, and analyst review.

## Current scope
**Phase 1: Software foundation.** The repository includes FastAPI, React and TypeScript, a transparent deterministic demonstration risk scorer, synthetic sample transactions, and tests. No machine-learning models have been trained yet. Demonstration scores are **not** fraud probabilities.

## Planned models
- Random Forest: supervised baseline classification.
- XGBoost: supervised gradient boosting.
- Isolation Forest: unsupervised anomaly detection.
- SHAP: post-training explanations for the fitted models.

Candidate datasets are the Kaggle European credit-card fraud dataset and PaySim. They use different schemas and domains, so their results must be evaluated separately unless a justified cross-dataset strategy is developed.

## Backend

Requires Python 3.11 or newer.

1. From `backend/`, create and activate a virtual environment.
2. Install: `pip install -e ".[dev]"`
3. Start: `uvicorn app.main:app --reload --port 8000`
4. Run tests: `pytest -q`

API documentation: http://localhost:8000/docs

## Frontend

Requires Node.js 20 or newer.

1. From `frontend/`, run `npm install`.
2. Run `npm run dev`.
3. Browse http://localhost:5173.

The Vite development server proxies `/api` to the backend on port 8000.

## MVP
- `GET /api/v1/health`: service status.
- `GET /api/v1/transactions/demo`: small hardcoded synthetic dataset.
- `POST /api/v1/transactions/analyze`: deterministic demonstration rules and an explanation of triggered factors.

This foundation is not connected to any bank and does not authorize, deny, or block real transactions. Do not submit real financial identifiers or personal data.

## Directory layout
- `backend/app/`: FastAPI routes, validation contracts and transparent demonstration scorer.
- `backend/tests/`: API tests.
- `frontend/src/`: responsive dashboard and demonstration transaction form.
- `docs/`: research architecture and evaluation roadmap.
- `.github/workflows/`: backend tests and frontend build checks.

## Evaluation integrity
Training and test results will only be reported after experiments on versioned datasets and held-out test sets. Accuracy or fraud-prevention claims are not appropriate for this initial phase.

## Local analyst authentication
After installing backend dependencies, run `python scripts/setup_auth.py` from backend. Save the three generated settings in backend/.env (ignored by git), and start uvicorn with `--env-file .env`. Sign in with the configured username and chosen password. Tokens are held in browser memory and expire after one hour; sign in again after expiry. This is a single analyst research account, not multi-user RBAC. Do not expose publicly without TLS, rate limiting, and deployment security review.
