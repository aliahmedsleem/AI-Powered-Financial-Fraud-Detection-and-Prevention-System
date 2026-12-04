import pytest

def test_log_odds_decomposition():
    pytest.importorskip("sklearn")
    import numpy as np
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    from app.ml.stack_explain import explain_stack
    x=np.array([[0,0,0],[1,0,1],[2,1,1],[3,2,2]])
    model=make_pipeline(StandardScaler(),LogisticRegression()).fit(x,[0,0,1,1])
    result=explain_stack({"stack":model,"model_order":["a","b","c"]},x[2])
    assert result["intercept"]+sum(result["contributions"].values())==pytest.approx(model.decision_function(x[2:3])[0])
