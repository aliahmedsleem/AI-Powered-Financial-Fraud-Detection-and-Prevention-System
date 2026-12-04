import pytest

def test_threshold_search():
    pytest.importorskip("sklearn")
    from app.ml.thresholds import select_threshold
    assert select_threshold([0,0,1,1],[.001,.002,.003,.004]) == pytest.approx(.003)
