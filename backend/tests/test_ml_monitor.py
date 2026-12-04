import random
from app.services import ml_monitor

def test_generated_features():
    for profile in ("normal","stress","mixed"):
        features=ml_monitor.generate(profile,random.Random(42))
        assert set(features)=={"step","amount","oldbalanceOrg","oldbalanceDest"}
        assert features["step"].is_integer()
        assert all(v>=0 for v in features.values())

def test_persist_and_review(monkeypatch):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.db import Base
    engine=create_engine("sqlite://")
    Base.metadata.create_all(engine)
    monkeypatch.setattr(ml_monitor,"Session",sessionmaker(bind=engine))
    monkeypatch.setattr(ml_monitor,"predict",lambda *args:{"suspected_fraud":True,"score":.99})
    row=ml_monitor.record("stress")
    assert ml_monitor.snapshot()["pending_alerts"]==1
    assert ml_monitor.review(row["id"],"cleared")
    assert not ml_monitor.review(row["id"],"suspected_fraud")
    assert ml_monitor.snapshot()["pending_alerts"]==0
