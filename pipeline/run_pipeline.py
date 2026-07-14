import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")

from extract.extract import extract
from load.load import load
from utils.db import get_engine
from utils.logger import log_run

def run_pipeline():
    engine = get_engine()
    start_time = time.time()

    print("=" * 50)
    print("STARTING PIPELINE RUN")
    print("=" * 50)

    try:
        # Stage 1: Extract
        print("\n[STAGE 1/2] Extract...")
        extracted_rows = extract()

        # Stage 2: Transform + Load (load.py already calls transform() internally)
        print("\n[STAGE 2/2] Transform + Load...")
        load()

        elapsed = round(time.time() - start_time, 2)
        print("\n" + "=" * 50)
        print(f"PIPELINE COMPLETE in {elapsed}s")
        print("=" * 50)

    except Exception as e:
        log_run(engine, stage="pipeline", rows_processed=0, status=f"failed: {str(e)}")
        print(f"\nPIPELINE FAILED: {e}")
        raise

if __name__ == "__main__":
    run_pipeline()