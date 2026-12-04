"""Stacking experiment using frozen V2 base models and disjoint temporal partitions."""
import argparse
import json
from pathlib import Path
import joblib
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, precision_score, recall_score, f1_score, confusion_matrix
from app.ml.features import load_dataset
from app.ml.thresholds import select_threshold

NAMES=("random_forest","xgboost","isolation_forest")

def raw_scores(bundles, X):
    return np.column_stack([(-bundles[n]["model"].decision_function(X) if n=="isolation_forest" else bundles[n]["model"].predict_proba(X)[:,1]) for n in NAMES])

def train(path,dataset,source,output):
    X,y=load_dataset(path,dataset)
    a,b=int(len(X)*.6),int(len(X)*.8)
    mid=a+(b-a)//2
    source=Path(source)/dataset
    output=Path(output)/dataset
    if source.resolve()==output.resolve():
        raise ValueError("V3 output must differ from V2 source")
    if (output/"metrics.json").exists():
        raise ValueError("Completed experiment exists; choose a new output")
    bundles={n:joblib.load(source/(n+".joblib")) for n in NAMES}
    if any(v["features"]!=list(X.columns) for v in bundles.values()):
        raise ValueError("Feature schema mismatch")
    if any(y.iloc[l:r].nunique()!=2 for l,r in ((a,mid),(mid,b),(b,len(X)))):
        raise ValueError("Both classes required in each partition")
    # Base models were fitted on the first 60%; raw scores avoid reusing V2 calibration.
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    stack=make_pipeline(StandardScaler(),LogisticRegression(class_weight="balanced",max_iter=1000,random_state=42))
    stack.fit(raw_scores(bundles,X.iloc[a:mid]),y.iloc[a:mid])
    selection=stack.predict_proba(raw_scores(bundles,X.iloc[mid:b]))[:,1]
    threshold=select_threshold(y.iloc[mid:b],selection)
    scores=stack.predict_proba(raw_scores(bundles,X.iloc[b:]))[:,1]
    ys=y.iloc[b:]
    pred=scores>=threshold
    tn,fp,fn,tp=confusion_matrix(ys,pred,labels=[0,1]).ravel()
    report={"stacking":{"average_precision":float(average_precision_score(ys,scores)),"precision":float(precision_score(ys,pred,zero_division=0)),"recall":float(recall_score(ys,pred,zero_division=0)),"f1":float(f1_score(ys,pred,zero_division=0)),"threshold":threshold,"confusion_matrix":dict(zip(("tn","fp","fn","tp"),map(int,(tn,fp,fn,tp))))}}
    output.mkdir(parents=True,exist_ok=True)
    joblib.dump({"stack":stack,"base_models":bundles,"features":list(X.columns),"threshold":threshold,"model_order":NAMES},output/"stacking.joblib")
    (output/"metrics.json").write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2),flush=True)
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("dataset",choices=["creditcard","paysim"])
    p.add_argument("csv")
    p.add_argument("--source",default="../models/artifacts_v2")
    p.add_argument("--output",default="../models/artifacts_v3")
    args=p.parse_args()
    train(args.csv,args.dataset,args.source,args.output)
