"""Combine already calibrated scores; weights must be validated offline."""
def combine(scores, weights):
    if not scores or set(scores) != set(weights):
        raise ValueError("Matching nonempty scores and weights required")
    if any(not 0 <= s <= 1 for s in scores.values()) or any(w < 0 for w in weights.values()):
        raise ValueError("Invalid calibrated scores or weights")
    total = sum(weights.values())
    if total <= 0:
        raise ValueError("Positive total weight required")
    return sum(scores[k] * weights[k] for k in scores) / total
