"""Explain positive-class raw forest output, not the calibrated decision score."""
from functools import lru_cache
from threading import RLock
from app.ml.inference import predict, load_bundle, SCHEMAS

lock=RLock()

@lru_cache(maxsize=2)
def explainer(dataset):
    import shap
    return shap.TreeExplainer(load_bundle(dataset)["model"],feature_perturbation="tree_path_dependent")

def explain(dataset,features):
    import numpy as np
    import pandas as pd
    result=predict(dataset,features)
    names=SCHEMAS[dataset]
    frame=pd.DataFrame([[features[n] for n in names]],columns=names)
    model=load_bundle(dataset)["model"]
    if list(model.classes_)!=[0,1]:
        raise RuntimeError("Unexpected model classes")
    raw=float(model.predict_proba(frame)[0,1])
    with lock:
        tree=explainer(dataset)
        values=tree.shap_values(frame)
        base=np.asarray(tree.expected_value,dtype=float)
    if isinstance(values,list):
        contributions=np.asarray(values[1])[0]
    else:
        array=np.asarray(values)
        if array.shape!=(1,len(names),2):
            raise RuntimeError("Unexpected SHAP output shape")
        contributions=array[0,:,1]
    if base.shape!=(2,) or contributions.shape!=(len(names),):
        raise RuntimeError("Unexpected SHAP output dimensions")
    baseline=float(base[1])
    reconstructed=float(baseline+contributions.sum())
    if not np.isfinite(contributions).all() or not np.isfinite(baseline) or not np.isclose(reconstructed,raw,atol=1e-5,rtol=1e-5):
        raise RuntimeError("SHAP additivity verification failed")
    return {**result,"explanation":{"method":"TreeSHAP","output":"raw_positive_class_score","baseline":baseline,"raw_score":raw,"reconstructed_score":reconstructed,"features":sorted([{"name":n,"value":features[n],"contribution":float(v)} for n,v in zip(names,contributions)],key=lambda x:abs(x["contribution"]),reverse=True)}}
