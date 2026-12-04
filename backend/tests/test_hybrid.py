import pytest
from app.ml.hybrid import combine

def test_weighted():
    assert combine({"a": .2, "b": .8}, {"a": 1, "b": 1}) == pytest.approx(.5)

def test_invalid():
    with pytest.raises(ValueError):
        combine({"a": 2}, {"a": 1})
