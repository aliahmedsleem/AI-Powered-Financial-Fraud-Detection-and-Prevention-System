# Architecture and Implementation Roadmap

## Scope
A graduation research prototype that ingests synthetic or published benchmark transactions, produces risk alerts, and supports later analyst workflows. The prototype is not connected to real banking systems.

## Current architecture (Phase 1)
```text
React + Vite dashboard
   | HTTP JSON /api/v1
FastAPI backend
   |-- Pydantic transaction validation
   |-- deterministic illustrative rule scoring
   |-- human-readable contributing factors
   +-- synthetic demonstration fixtures
```

The rules are a temporary test harness, not a trained classifier, probability estimator, or a validated anti-fraud policy. Explanations currently describe triggered rules and are not SHAP output.

## Planned architecture (future phases)
```text
CSV/PaySim benchmark data -> validation -> preprocessing -> versioned features
                                                        |
                                              leakage-safe train/validation/test
                                                        |
                                  Random Forest / XGBoost / Isolation Forest
                                                        |
                                      calibrated risk and combined decision
                                                        |
                                      SHAP explanations + evidence review
                                                        |
                               FastAPI inference -> PostgreSQL -> React dashboard
```

## Work phases
1. **Foundation:** frontend and backend shell, typed contracts, basic tests (current).
2. **Data ingestion:** schema-aware dataset adapters, synthetic simulation, validation, audit log, PostgreSQL persistence. Never expose raw credit-card identifiers.
3. **Model training:** leakage checks, stratified train/validation/test for static datasets, time-aware splits where possible, preprocessing fit only on train split, class imbalance handling.
4. **Evaluation:** confusion matrix, precision, recall, F1, PR-AUC, ROC-AUC, recall at fixed false positive rate, calibration, inference latency and drift experiments. Separate reported metrics per dataset.
5. **Explainability:** model-appropriate SHAP, risk explanations, analyst feedback and auditable review states.
6. **Production-hardening research:** role-based access control, deployment, observability, security tests, reproducible training documentation.

## Security principles
Synthetic sample only; no real payments; least privilege; non-sensitive logs; input validation; model-version labeling; explicit human review before high-stakes decisions. Credentials must be configured in deployment secrets, never in source control.

## Research reporting
Do not present baseline rule scores as ML predictions. Do not publish invented accuracy, latency, or fraud prevention statistics. Keep all evaluation artifacts traceable to a dataset, split, code revision, and model version.
