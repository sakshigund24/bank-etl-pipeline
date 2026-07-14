import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from utils.db import get_engine
from utils.logger import log_run
from transform.transform import transform

def load():
    engine = get_engine()

    df = transform()

    with engine.connect() as conn:
        conn.execute(text("TRUNCATE TABLE fraud_flags RESTART IDENTITY"))
        conn.commit()

    # --- Bulk load transactions via a staging table, then one upsert statement ---
    staging_cols = ["time_offset", "amount", "transaction_hour", "is_night_transaction", "amount_bucket", "actual_class"]
    df[staging_cols].to_sql("staging_transactions", engine, if_exists="replace", index=False, method="multi", chunksize=10000)
    print(f"Staged {len(df)} rows for bulk upsert")

    with engine.connect() as conn:
        conn.execute(text("""
            INSERT INTO transactions (time_offset, amount, transaction_hour, is_night_transaction, amount_bucket, actual_class)
            SELECT time_offset, amount, transaction_hour, is_night_transaction, amount_bucket, actual_class
            FROM staging_transactions
            ON CONFLICT (time_offset, amount)
            DO UPDATE SET
                transaction_hour = EXCLUDED.transaction_hour,
                is_night_transaction = EXCLUDED.is_night_transaction,
                amount_bucket = EXCLUDED.amount_bucket,
                actual_class = EXCLUDED.actual_class
        """))
        conn.execute(text("DROP TABLE staging_transactions"))
        conn.commit()
    print("Bulk upsert into transactions complete")

    # --- Map transaction_id back onto df so we can bulk-insert fraud_flags ---
    import pandas as pd
    id_map = pd.read_sql("SELECT transaction_id, time_offset, amount FROM transactions", engine)
    df = df.merge(id_map, on=["time_offset", "amount"], how="left")

    flags_df = df[df["risk_score"] > 0][["transaction_id", "risk_score", "flag_reason"]]
    flags_df.to_sql("fraud_flags", engine, if_exists="append", index=False, method="multi", chunksize=10000)
    print(f"Bulk inserted {len(flags_df)} rows into fraud_flags")

    log_run(engine, stage="load", rows_processed=len(df), status="success")
    print(f"Done. {len(df)} transactions loaded, {len(flags_df)} flagged as risky.")

if __name__ == "__main__":
    load()
    