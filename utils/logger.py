from sqlalchemy import text
from datetime import datetime

def log_run(engine, stage: str, rows_processed: int, status: str = "success"):
    """Writes one row to pipeline_runs so you can track pipeline health over time"""
    with engine.connect() as conn:
        conn.execute(
            text("""
                INSERT INTO pipeline_runs (stage, rows_processed, status, run_at)
                VALUES (:stage, :rows, :status, :run_at)
            """),
            {"stage": stage, "rows": rows_processed, "status": status, "run_at": datetime.now()}
        )
        conn.commit()
    print(f"[{stage.upper()}] {rows_processed} rows — {status}")