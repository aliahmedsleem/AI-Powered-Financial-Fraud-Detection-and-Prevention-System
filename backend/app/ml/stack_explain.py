"""Explain the stacking decision in standardized base-score space."""
import numpy as np

def explain_stack(bundle, raw):
    pipeline=bundle["stack"]
    standardized=pipeline.named_steps["standardscaler"].transform(np.asarray(raw,dtype=float).reshape(1,-1))[0]
    model=pipeline.named_steps["logisticregression"]
    contributions=standardized*model.coef_[0]
    return {"space":"stacking_log_odds","intercept":float(model.intercept_[0]),"contributions":{n:float(v) for n,v in zip(bundle["model_order"],contributions)}}
