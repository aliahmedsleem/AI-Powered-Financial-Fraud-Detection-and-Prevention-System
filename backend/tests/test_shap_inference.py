import pytest

def test_real_tree_shap(monkeypatch):
    np=pytest.importorskip("numpy")
    pd=pytest.importorskip("pandas")
    pytest.importorskip("shap")
    pytest.importorskip("sklearn")
    from sklearn.ensemble import RandomForestClassifier
    from app.ml import inference, shap_inference
    names=inference.SCHEMAS["paysim"]
    x=pd.DataFrame(np.arange(40).reshape(10,4),columns=names)
    model=RandomForestClassifier(n_estimators=5,random_state=42).fit(x,[0]*5+[1]*5)
    bundle={"model":model,"threshold":.5}
    monkeypatch.setattr(inference,"load_bundle",lambda _:bundle)
    monkeypatch.setattr(shap_inference,"load_bundle",lambda _:bundle)
    shap_inference.explainer.cache_clear()
    try:
        result=shap_inference.explain("paysim",{k:float(v) for k,v in x.iloc[8].items()})
        exp=result["explanation"]
        assert len(exp["features"])==4
        assert exp["baseline"]+sum(f["contribution"] for f in exp["features"])==pytest.approx(exp["raw_score"],abs=1e-5)
    finally:
        shap_inference.explainer.cache_clear()
