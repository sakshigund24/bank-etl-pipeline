import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
import numpy as np
from utils.db import get_engine

def bucket_amount(amount):
    if amount < 10:
        return "low"
    elif amount < 100:
        return "medium"
    elif amount < 1000:
        return "high"
    else:
        return "very_high"

def add_risk_scoring(df):
    """Vectorized version of the old row-by-row compute_risk_score — same logic, no .iterrows()"""
    score = np.zeros(len(df))
    reasons = pd.Series([[] for _ in range(len(df))])

    high_amount_mask = df["amount"] > 2000
    score += high_amount_mask * 40
    reasons[high_amount_mask] = reasons[high_amount_mask].apply(lambda r: r + ["high_amount"])

    night_mask = df["is_night_transaction"]
    score += night_mask * 30
    reasons[night_mask] = reasons[night_mask].apply(lambda r: r + ["night_transaction"])

    very_high_mask = df["amount_bucket"] == "very_high"
    score += very_high_mask * 20
    reasons[very_high_mask] = reasons[very_high_mask].apply(lambda r: r + ["very_high_bucket"])

    df["risk_score"] = score
    df["flag_reason"] = reasons.apply(lambda r: ", ".join(r) if r else "none")
    return df

def transform():
    engine = get_engine()

    df = pd.read_sql("SELECT * FROM raw_transactions", engine)
    print(f"Read {len(df)} rows from raw_transactions")

    df = df.drop_duplicates(subset=["time_offset", "amount"])
    df = df.dropna(subset=["time_offset", "amount"])
    df = df.reset_index(drop=True)

    df["transaction_hour"] = ((df["time_offset"] // 3600) % 24).astype(int)
    df["is_night_transaction"] = df["transaction_hour"].apply(lambda h: h < 6 or h >= 22)
    df["amount_bucket"] = df["amount"].apply(bucket_amount)
    df["actual_class"] = df["class"]

    df = add_risk_scoring(df)

    print(f"After cleaning: {len(df)} rows")
    return df

if __name__ == "__main__":
    transform()