"""Transparent demonstration rules; NOT a trained fraud model."""
from app.schemas import AnalysisResult, RiskFactor, TransactionInput, TransactionType


def analyze(transaction: TransactionInput) -> AnalysisResult:
    factors: list[RiskFactor] = []

    def add(code: str, description: str, points: int) -> None:
        factors.append(RiskFactor(code=code, description=description, points=points))

    if transaction.amount >= 10000:
        add("high_amount", "Large transaction amount in demonstration thresholds", 25)
    elif transaction.amount >= 3000:
        add("elevated_amount", "Elevated transaction amount in demonstration thresholds", 10)
    if transaction.previous_transactions_24h >= 20:
        add("high_velocity", "High number of transactions within 24 hours", 30)
    elif transaction.previous_transactions_24h >= 8:
        add("elevated_velocity", "Elevated number of transactions within 24 hours", 12)
    if transaction.hour_of_day <= 4:
        add("unusual_hour", "Transaction occurred in an early-morning hour", 10)
    if transaction.account_age_days < 7:
        add("new_account", "Account is less than seven days old", 15)
    if transaction.international:
        add("international", "Transaction is flagged as international", 10)
    if transaction.transaction_type in (TransactionType.transfer, TransactionType.cash_out):
        add("transfer_or_cashout", "Transaction is a transfer or cash-out", 5)

    score = min(100, sum(item.points for item in factors))
    level = "high" if score >= 60 else "medium" if score >= 30 else "low"
    action = "manual_review" if level == "high" else "monitor" if level == "medium" else "allow_demo"
    return AnalysisResult(
        risk_score=score,
        risk_level=level,
        recommended_action=action,
        method="illustrative_rules_v1",
        model_trained=False,
        factors=factors,
    )
