"""Synthetic research transactions, not a banking connection."""
import random
from app.schemas import TransactionInput
from app.services.transactions import record

def generate(profile="mixed", rng=None):
    rng = rng or random.SystemRandom()
    suspicious = profile == "stress" or (profile == "mixed" and rng.random() < .2)
    return TransactionInput(
        amount=round(rng.uniform(10000, 25000) if suspicious else rng.uniform(10, 900), 2),
        transaction_type=rng.choice(["TRANSFER", "CASH_OUT"] if suspicious else ["PAYMENT", "DEBIT", "CASH_IN"]),
        hour_of_day=rng.randint(0, 4) if suspicious else rng.randint(8, 22),
        previous_transactions_24h=rng.randint(20, 40) if suspicious else rng.randint(0, 5),
        account_age_days=rng.randint(0, 6) if suspicious else rng.randint(30, 2000),
        international=suspicious and rng.random() < .5,
    )

def simulate(profile):
    return record(generate(profile))
