"""Read-only registry of locally generated benchmark reports."""
import json
import os
import math
from pathlib import Path

ROOT = Path(os.getenv("FRAUD_MODEL_DIR", str(Path(__file__).resolve().parents[3] / "models" / "artifacts")))
DATASETS = ("creditcard", "paysim")
MODELS = ("random_forest", "xgboost", "isolation_forest")
METRICS = ("average_precision", "precision", "recall", "f1", "threshold")

def registry():
    result = []
    for dataset in DATASETS:
        folder = ROOT / dataset
        report = {}
        try:
            raw = json.loads((folder / "metrics.json").read_text())
            if isinstance(raw, dict):
                report = raw
        except (OSError, ValueError):
            pass
        for name in MODELS:
            artifact = folder / (name + ".joblib")
            values = report.get(name)
            valid = isinstance(values, dict) and all(type(values.get(k)) in (int,float) and math.isfinite(values[k]) and (k == "threshold" or 0 <= values[k] <= 1) for k in METRICS)
            result.append({"dataset":dataset,"model":name,"artifact_available":artifact.is_file(),"status":"reported" if artifact.is_file() and valid else "not_ready","metrics":{k:values[k] for k in METRICS} if valid and artifact.is_file() else None})
    return result
