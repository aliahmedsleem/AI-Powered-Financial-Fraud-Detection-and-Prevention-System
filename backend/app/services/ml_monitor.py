from datetime import datetime, timezone
import random
from sqlalchemy import select, func, update
from app.db import Session
from app.models import MLTransaction
from app.ml.inference import predict

def generate(profile,rng=None):
    rng=rng or random.Random()
    stress=profile=="stress" or (profile=="mixed" and rng.random()<.2)
    amount=round(rng.uniform(10000,500000) if stress else rng.uniform(10,5000),2)
    return {"step":float(rng.randint(1,743)),"amount":amount,"oldbalanceOrg":amount if stress else round(amount+rng.uniform(0,50000),2),"oldbalanceDest":0.0 if stress else round(rng.uniform(0,100000),2)}

def serialize(row):
    return {"id":row.id,"features":row.features,"prediction":row.prediction,"created_at":row.created_at,"review_status":row.review_status}

def record(profile):
    features=generate(profile)
    prediction=predict("paysim",features)
    with Session.begin() as session:
        row=MLTransaction(features=features,prediction=prediction,created_at=datetime.now(timezone.utc).isoformat(),suspected=prediction["suspected_fraud"])
        session.add(row)
        session.flush()
        return serialize(row)

def snapshot(limit=100):
    with Session() as session:
        total=session.scalar(select(func.count()).select_from(MLTransaction))
        suspected=session.scalar(select(func.count()).select_from(MLTransaction).where(MLTransaction.suspected.is_(True)))
        pending=session.scalar(select(func.count()).select_from(MLTransaction).where(MLTransaction.suspected.is_(True),MLTransaction.review_status=="pending"))
        rows=session.scalars(select(MLTransaction).order_by(MLTransaction.id.desc()).limit(limit))
        return {"total":total,"suspected":suspected,"pending_alerts":pending,"items":[serialize(r) for r in rows]}

def review(id,status):
    with Session.begin() as session:
        result=session.execute(update(MLTransaction).where(MLTransaction.id==id,MLTransaction.suspected.is_(True),MLTransaction.review_status=="pending").values(review_status=status))
        return result.rowcount==1
