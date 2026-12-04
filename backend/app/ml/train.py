"""Offline benchmark training; separate artifacts for each dataset."""
import argparse
import json
import os
import tempfile
import time
from pathlib import Path
import joblib
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import average_precision_score, precision_score, recall_score, f1_score
from xgboost import XGBClassifier
from app.ml.features import load_dataset

def train(path, dataset, output):
    X, y = load_dataset(path, dataset)
    n = len(X)
    a, b = int(n * .6), int(n * .8)
    xt, xv, xs = X.iloc[:a], X.iloc[a:b], X.iloc[b:]
    yt, yv, ys = y.iloc[:a], y.iloc[a:b], y.iloc[b:]
    if any(z.nunique() != 2 for z in (yt, yv, ys)):
        raise ValueError("Each temporal split must contain both classes")
    models = {
        "random_forest": RandomForestClassifier(n_estimators=150, class_weight="balanced", random_state=42, n_jobs=-1),
        "xgboost": XGBClassifier(n_estimators=150, max_depth=5, scale_pos_weight=float((yt == 0).sum() / (yt == 1).sum()), random_state=42, n_jobs=4),
        "isolation_forest": IsolationForest(n_estimators=100, random_state=42, n_jobs=-1),
    }
    output = Path(output) / dataset
    output.mkdir(parents=True, exist_ok=True)
    report = {}
    # Invalidate old report before replacing artifacts to avoid stale metrics.
    (output / 'metrics.json').unlink(missing_ok=True)
    for name, model in models.items():
        anomaly = name == "isolation_forest"
        started = time.perf_counter()
        model.fit(xt[yt == 0]) if anomaly else model.fit(xt, yt)
        fit_seconds = time.perf_counter() - started
        score = lambda x: -model.decision_function(x) if anomaly else model.predict_proba(x)[:, 1]
        validation = score(xv)
        import numpy as np
        thresholds = np.unique(np.quantile(validation, np.linspace(0, 1, 101)))
        threshold = float(max(thresholds, key=lambda t: f1_score(yv, validation >= t, zero_division=0)))
        test = score(xs)
        pred = test >= threshold
        report[name] = {"fit_seconds": fit_seconds, "train_rows": len(xt), "validation_rows": len(xv), "test_rows": len(xs), "average_precision": float(average_precision_score(ys, test)), "precision": float(precision_score(ys, pred, zero_division=0)), "recall": float(recall_score(ys, pred, zero_division=0)), "f1": float(f1_score(ys, pred, zero_division=0)), "threshold": threshold}
        with tempfile.NamedTemporaryFile(dir=output, delete=False) as tmp:
            temporary = Path(tmp.name)
        try:
            joblib.dump({"model": model, "features": list(X.columns), "threshold": threshold}, temporary)
            os.replace(temporary, output / (name + ".joblib"))
        finally:
            temporary.unlink(missing_ok=True)
    temporary_report = output / "metrics.json.tmp"
    temporary_report.write_text(json.dumps(report, indent=2))
    os.replace(temporary_report, output / "metrics.json")
    return report

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("dataset", choices=["creditcard", "paysim"])
    parser.add_argument("csv")
    parser.add_argument("--output", default="../models/artifacts")
    args = parser.parse_args()
    print(json.dumps(train(args.csv, args.dataset, args.output), indent=2))
