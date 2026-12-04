import json
from app.ml import registry

def test_registry_requires_artifact_and_metrics(tmp_path, monkeypatch):
    monkeypatch.setattr(registry,"ROOT",tmp_path)
    assert len(registry.registry()) == 6
    assert all(r["status"]=="not_ready" for r in registry.registry())
    folder=tmp_path/"creditcard"
    folder.mkdir()
    (folder/"random_forest.joblib").touch()
    (folder/"metrics.json").write_text(json.dumps({"random_forest":{"average_precision":.8,"precision":.7,"recall":.6,"f1":.65,"threshold":.5}}))
    assert registry.registry()[0]["status"]=="reported"
    (folder/"metrics.json").write_text("invalid")
    assert registry.registry()[0]["metrics"] is None
