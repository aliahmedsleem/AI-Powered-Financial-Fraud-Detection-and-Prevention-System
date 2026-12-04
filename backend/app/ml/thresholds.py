"""Validation-only threshold selection using all distinct score boundaries."""
import numpy as np
from sklearn.metrics import precision_recall_curve

def select_threshold(y, scores, min_recall=0.0):
    p,r,t=precision_recall_curve(y,scores)
    p,r=p[:-1],r[:-1]
    f=np.divide(2*p*r,p+r,out=np.zeros_like(p),where=(p+r)>0)
    eligible=np.flatnonzero(r>=min_recall)
    if not len(eligible):
        raise ValueError("No eligible threshold")
    i=max(eligible,key=lambda j:(f[j],p[j],t[j]))
    return float(t[i])
