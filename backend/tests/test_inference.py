import pytest
from app.ml import inference

def test_exact_schema():
    pytest.importorskip("pandas")
    with pytest.raises(ValueError):
        inference.predict("paysim",{"amount":1.0})

def test_prediction(monkeypatch):
    pytest.importorskip("pandas")
    np = pytest.importorskip("numpy")
    class Model:
        def predict_proba(self,frame):
            assert list(frame.columns)==inference.SCHEMAS["paysim"]
            return np.array([[.1,.9]])
    monkeypatch.setattr(inference,"load_bundle",lambda _:{"model":Model(),"threshold":.8})
    result=inference.predict("paysim",dict.fromkeys(inference.SCHEMAS["paysim"],1.0))
    assert result["suspected_fraud"] and result["model_trained"]
