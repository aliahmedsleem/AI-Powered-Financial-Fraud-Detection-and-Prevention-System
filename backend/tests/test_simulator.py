import random
from app.services.simulator import generate
from app.risk import analyze

def test_profiles():
    rng = random.Random(42)
    for _ in range(20):
        assert analyze(generate("normal", rng)).risk_level == "low"
        assert analyze(generate("stress", rng)).risk_level == "high"
