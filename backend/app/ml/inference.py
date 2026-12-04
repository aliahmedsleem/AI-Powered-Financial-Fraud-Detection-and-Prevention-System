"""Local trusted artifact inference; never accept uploaded serialized models."""
import os
from pathlib import Path
from functools import lru_cache
import math

ROOT=Path(__file__).resolve().parents[3]/"models"
SCHEMAS={"creditcard":["Time","Amount"]+[f"V{i}" for i in range(1,29)],"paysim":["step","amount","oldbalanceOrg","oldbalanceDest"]}

@lru_cache(maxsize=4)
def load_bundle(dataset):
    import joblib
    root=Path(os.getenv("FRAUD_INFERENCE_ROOT",str(ROOT)))
    path=root/("artifacts_v2" if dataset=="creditcard" else "artifacts_paysim")/dataset/"random_forest.joblib"
    bundle=joblib.load(path)
    if bundle["features"]!=SCHEMAS[dataset]:
        raise ValueError("Artifact schema mismatch")
    return bundle

def predict(dataset,features):
    import pandas as pd
    names=SCHEMAS[dataset]
    if set(features)!=set(names) or not all(math.isfinite(v) for v in features.values()):
        raise ValueError("Exact finite feature schema required")
    if dataset=="paysim" and (any(v<0 for v in features.values()) or not features["step"].is_integer()):
        raise ValueError("PaySim requires nonnegative values and integer step")
    if dataset=="creditcard" and (features["Time"]<0 or features["Amount"]<0):
        raise ValueError("Time and Amount must be nonnegative")
    bundle=load_bundle(dataset)
    frame=pd.DataFrame([[features[n] for n in names]],columns=names)
    raw=float(bundle["model"].predict_proba(frame)[0,1])
    score=float(bundle["calibrator"].predict([raw])[0]) if "calibrator" in bundle else raw
    threshold=float(bundle["threshold"])
    if not all(math.isfinite(v) and 0<=v<=1 for v in (score,threshold)):
        raise RuntimeError("Invalid artifact output")
    return {"dataset":dataset,"model":"random_forest_v2" if dataset=="creditcard" else "random_forest_paysim","score":score,"threshold":threshold,"suspected_fraud":score>=threshold,"model_trained":True,"score_kind":"isotonic_score" if "calibrator" in bundle else "uncalibrated_model_score"}
