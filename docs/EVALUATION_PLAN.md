# Dataset and Evaluation Plan

## Candidate datasets
- **European credit-card fraud dataset** (public Kaggle mirror, anonymized PCA features, severe class imbalance). Label: Class.
- **PaySim** (synthetic mobile-money financial transactions). Fraud label: isFraud.

Use separate feature-processing adapters because these datasets represent different transaction domains and feature spaces.

## Reproducible experiments
- Record dataset source, license/terms, file hash, feature list, row count, missing values, and class distribution.
- Identify duplicate records, target leakage, and temporal leakage. Keep a genuinely held-out test set.
- Establish a simple dummy-classifier baseline before Random Forest, XGBoost and Isolation Forest.
- Evaluate models individually, then design a justified hybrid ensemble with validation-only threshold tuning.
- Favor PR-AUC and recall/precision trade-offs under severe imbalance; compare against ROC-AUC without relying on accuracy alone.
- Record latency on declared hardware, random seeds, dependencies, and model artifacts.
- Explain supervised-model predictions with SHAP after training; report explanation limitations and potential correlations.

## Current evidence
Only static synthetic test fixtures and hand-written demonstration rules exist. No datasets have been downloaded, no ML experiments run, and no performance claims are available.
