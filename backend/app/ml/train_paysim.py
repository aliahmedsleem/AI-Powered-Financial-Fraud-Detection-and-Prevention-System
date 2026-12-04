"""Memory-conscious PaySim experiment, full chronological validation and test."""
import argparse
import json
import time
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import average_precision_score, precision_score, recall_score, f1_score, confusion_matrix
from xgboost import XGBClassifier
from app.ml.thresholds import select_threshold

FEATURES=["step","amount","oldbalanceOrg","oldbalanceDest"]
def train(csv,output,device="cpu"):
    print("Reading PaySim features",flush=True)
    frame=pd.read_csv(csv,usecols=FEATURES+["isFraud"],dtype={k:"float32" for k in FEATURES}|{"isFraud":"int8"}).dropna().sort_values("step",kind="stable")
    if not frame.isFraud.isin([0,1]).all():
        raise ValueError("Invalid labels")
    steps=np.sort(frame.step.unique())
    a,b=steps[int(len(steps)*.6)],steps[int(len(steps)*.8)]
    tr=frame[frame.step<a]; va=frame[(frame.step>=a)&(frame.step<b)]; te=frame[frame.step>=b]
    del frame
    if any(f.isFraud.nunique()!=2 for f in (tr,va,te)):
        raise ValueError("Both classes required per partition")
    normal=tr[tr.isFraud==0]
    sample=pd.concat([normal.sample(n=min(300000,len(normal)),random_state=42),tr[tr.isFraud==1]])
    anomaly_sample=normal.sample(n=min(100000,len(normal)),random_state=42)
    folder=Path(output)/"paysim"
    if (folder/"metrics.json").exists():
        raise ValueError("Completed experiment exists; choose another output")
    folder.mkdir(parents=True,exist_ok=True)
    models={"random_forest":RandomForestClassifier(n_estimators=150,max_depth=16,min_samples_leaf=3,class_weight="balanced_subsample",n_jobs=6,random_state=42),"xgboost":XGBClassifier(n_estimators=200,max_depth=5,learning_rate=.08,tree_method="hist",device=device,n_jobs=6,scale_pos_weight=float((tr.isFraud==0).sum()/(tr.isFraud==1).sum()),random_state=42),"isolation_forest":IsolationForest(n_estimators=100,n_jobs=6,random_state=42)}
    report={}
    for name,model in models.items():
        print("Training",name,flush=True)
        fit=sample if name=="random_forest" else anomaly_sample if name=="isolation_forest" else tr
        start=time.perf_counter()
        if name=="isolation_forest": model.fit(fit[FEATURES])
        else: model.fit(fit[FEATURES],fit.isFraud)
        elapsed=time.perf_counter()-start
        def score(f):
            return np.concatenate([(-model.decision_function(chunk[FEATURES]) if name=="isolation_forest" else model.predict_proba(chunk[FEATURES])[:,1]) for chunk in (f.iloc[i:i+100000] for i in range(0,len(f),100000))])
        threshold=select_threshold(va.isFraud,score(va))
        scores=score(te); pred=scores>=threshold
        tn,fp,fn,tp=confusion_matrix(te.isFraud,pred,labels=[0,1]).ravel()
        report[name]={"average_precision":float(average_precision_score(te.isFraud,scores)),"precision":float(precision_score(te.isFraud,pred,zero_division=0)),"recall":float(recall_score(te.isFraud,pred,zero_division=0)),"f1":float(f1_score(te.isFraud,pred,zero_division=0)),"threshold":threshold,"fit_seconds":elapsed,"fit_rows":len(fit),"train_rows":len(tr),"validation_rows":len(va),"test_rows":len(te),"confusion_matrix":dict(zip(("tn","fp","fn","tp"),map(int,(tn,fp,fn,tp))))}
        joblib.dump({"model":model,"features":FEATURES,"threshold":threshold},folder/(name+".joblib"))
        print(json.dumps(report[name]),flush=True)
    (folder/"metrics.json").write_text(json.dumps(report,indent=2))
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--output",default="../models/artifacts_paysim")
    p.add_argument("--device",choices=["cpu","cuda"],default="cpu")
    args=p.parse_args()
    train(args.csv,args.output,args.device)
