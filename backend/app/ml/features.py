"""Dataset-specific features; never include labels or post-transaction balances."""
import pandas as pd

def load_dataset(path, dataset):
    frame = pd.read_csv(path)
    if dataset == "creditcard":
        columns = ["Time", "Amount"] + [f"V{i}" for i in range(1, 29)]
        label = "Class"
    elif dataset == "paysim":
        columns = ["step", "amount", "oldbalanceOrg", "oldbalanceDest"]
        label = "isFraud"
    else:
        raise ValueError("Unknown dataset")
    required = columns + [label]
    if not set(required).issubset(frame.columns):
        raise ValueError("Missing required columns")
    frame = frame[required].drop_duplicates().dropna().sort_values(columns[0], kind="stable")
    if not frame[label].isin([0, 1]).all():
        raise ValueError("Expected binary labels")
    return frame[columns], frame[label].astype(int)
