import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from sqlalchemy import text
from utils.db import get_engine
from utils.logger import log_run

CSV_PATH = "data/transactions.csv"
CHUNK_SIZE = 10000

def extract():
    engine = get_engine()
    total_rows = 0

    # Clear staging table before each run so re-runs don't duplicate data
    with engine.connect() as conn:
        conn.execute(text("TRUNCATE TABLE raw_transactions RESTART IDENTITY"))
        conn.commit()

    for chunk in pd.read_csv(CSV_PATH, chunksize=CHUNK_SIZE):
        records = []
        for _, row in chunk.iterrows():
            records.append({
                "time_offset": row["Time"],
                "amount": row["Amount"],
                "class": int(row["Class"]),
                "raw_payload": row.to_json()
            })

        chunk_df = pd.DataFrame(records)
        chunk_df.to_sql("raw_transactions", engine, if_exists="append", index=False)
        total_rows += len(chunk_df)
        print(f"Loaded chunk — running total: {total_rows}")

    log_run(engine, stage="extract", rows_processed=total_rows, status="success")
    return total_rows

if __name__ == "__main__":
    extract()