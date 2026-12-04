"""Independent V2 experiment. Preserve V1 artifacts and temporal split."""
import argparse
import json
import time
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.metrics import average_precision_score, precision_score, recall_score, f1_score, confusion_matrix, precision_recall_curve
from sklearn.isotonic import IsotonicRegression
from xgboost import XGBClassifier
from app.ml.features import load_dataset
from app.ml.thresholds import select_threshold

def train(path,dataset,output):
    X,y=load_dataset(path,dataset)
    a,b=int(len(X)*.6),int(len(X)*.8)
    xt,xv,xs=X.iloc[:a],X.iloc[a:b],X.iloc[b:]
    yt,yv,ys=y.iloc[:a],y.iloc[a:b],y.iloc[b:]
    mid=len(xv)//2
    xc,xd=xv.iloc[:mid],xv.iloc[mid:]
    yc,yd=yv.iloc[:mid],yv.iloc[mid:]
    if any(z.nunique()!=2 for z in (yt,yc,yd,ys)):
        raise ValueError("Each train/calibration/selection/test partition needs both classes")
    folder=Path(output)/dataset
    folder.mkdir(parents=True,exist_ok=True)
    if (folder/"metrics.json").exists():
        raise ValueError("Output already contains a completed experiment; choose another output")
    models={
        "random_forest":RandomForestClassifier(n_estimators=200,min_samples_leaf=2,class_weight="balanced_subsample",random_state=42,n_jobs=-1),
        "xgboost":XGBClassifier(n_estimators=250,max_depth=4,learning_rate=.05,scale_pos_weight=float((yt==0).sum()/(yt==1).sum()),random_state=42,n_jobs=4),
        "isolation_forest":IsolationForest(n_estimators=150,random_state=42,n_jobs=-1),
    }
    report={}
    val,test={},{}
    def evaluate(name,vs,ts,seconds):
        threshold=select_threshold(yd,vs)
        pred=ts>=threshold
        tn,fp,fn,tp=confusion_matrix(ys,pred,labels=[0,1]).ravel()
        p,r,t=precision_recall_curve(ys,ts)
        indices=np.unique(np.linspace(0,len(p)-1,min(500,len(p)),dtype=int))
        (folder/(name+"_pr_curve.json")).write_text(json.dumps({"precision":p[indices].tolist(),"recall":r[indices].tolist()}))
        report[name]={"average_precision":float(average_precision_score(ys,ts)),"precision":float(precision_score(ys,pred,zero_division=0)),"recall":float(recall_score(ys,pred,zero_division=0)),"f1":float(f1_score(ys,pred,zero_division=0)),"threshold":threshold,"fit_seconds":seconds,"confusion_matrix":{"tn":int(tn),"fp":int(fp),"fn":int(fn),"tp":int(tp)}}
        print(name,json.dumps(report[name]),flush=True)
        return threshold
    for name,model in models.items():
        print("Training",name,flush=True)
        start=time.perf_counter()
        anomaly=name=="isolation_forest"
        model.fit(xt[yt==0]) if anomaly else model.fit(xt,yt)
        elapsed=time.perf_counter()-start
        def score(x):
            return -model.decision_function(x) if anomaly else model.predict_proba(x)[:,1]
        calibration=IsotonicRegression(out_of_bounds="clip").fit(score(xc),yc)
        val[name]=calibration.predict(score(xd))
        test[name]=calibration.predict(score(xs))
        threshold=evaluate(name,val[name],test[name],elapsed)
        joblib.dump({"model":model,"calibrator":calibration,"features":list(X.columns),"threshold":threshold},folder/(name+".joblib"))
    candidates=[(a,b,10-a-b) for a in range(11) for b in range(11-a)]
    names=list(models)
    def blend(scores,w):
        return sum(scores[n]*v/10 for n,v in zip(names,w))
    def quality(w):
        s=blend(val,w)
        return f1_score(yd,s>=select_threshold(yd,s),zero_division=0)
    weights=max(candidates,key=quality)
    threshold=evaluate("hybrid",blend(val,weights),blend(test,weights),0.0)
    (folder/"hybrid.json").write_text(json.dumps({"weights":dict(zip(names,[w/10 for w in weights])),"threshold":threshold,"features":list(X.columns)},indent=2))
    (folder/"split.json").write_text(json.dumps({"train":len(xt),"calibration":len(xc),"selection":len(xd),"test":len(xs)},indent=2))
    (folder/"metrics.json").write_text(json.dumps(report,indent=2))
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("dataset",choices=["creditcard","paysim"])
    p.add_argument("csv")
    p.add_argument("--output",default="../models/artifacts_v2")
    args=p.parse_args()
    train(args.csv,args.dataset,args.output)
