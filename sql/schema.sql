-- Raw staging table: mirrors the CSV structure exactly, no transformation
CREATE TABLE IF NOT EXISTS raw_transactions (
    id SERIAL PRIMARY KEY,
    time_offset NUMERIC,
    amount NUMERIC,
    class INTEGER,
    raw_payload JSONB,          -- stores full row as JSON so no columns are ever lost
    loaded_at TIMESTAMP DEFAULT NOW()
);

-- Cleaned, typed table used by the rest of the pipeline
CREATE TABLE IF NOT EXISTS transactions (
    transaction_id SERIAL PRIMARY KEY,
    time_offset NUMERIC NOT NULL,
    amount NUMERIC NOT NULL,
    transaction_hour INTEGER,
    is_night_transaction BOOLEAN,
    amount_bucket VARCHAR(20),
    actual_class INTEGER,        -- ground-truth fraud label from dataset, for validation
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE (time_offset, amount)  -- lets us upsert without duplicates
);

-- Fraud scoring output, kept separate from the core transaction record
CREATE TABLE IF NOT EXISTS fraud_flags (
    flag_id SERIAL PRIMARY KEY,
    transaction_id INTEGER REFERENCES transactions(transaction_id),
    risk_score NUMERIC,
    flag_reason TEXT,
    flagged_at TIMESTAMP DEFAULT NOW()
);

-- Pipeline run log — lets your dashboard/demo show "last run: X rows processed"
CREATE TABLE IF NOT EXISTS pipeline_runs (
    run_id SERIAL PRIMARY KEY,
    stage VARCHAR(20),           -- 'extract' | 'transform' | 'load'
    rows_processed INTEGER,
    status VARCHAR(20),
    run_at TIMESTAMP DEFAULT NOW()
);