# Bank Transaction ETL & Fraud Analytics Pipeline

A production-style **Python ETL pipeline** that ingests raw banking transaction data, performs data cleaning and feature engineering, calculates rule-based fraud risk scores, stores processed data in PostgreSQL, and visualizes analytics through an interactive Streamlit dashboard.

---

# Architecture

```text
                     +----------------------+
                     | Kaggle CSV Dataset   |
                     | transactions.csv     |
                     +----------+-----------+
                                |
                                v
                     +----------------------+
                     |      EXTRACT         |
                     | Read CSV in chunks   |
                     | Load to staging      |
                     +----------+-----------+
                                |
                                v
                     +----------------------+
                     |     TRANSFORM        |
                     | Clean data           |
                     | Feature engineering  |
                     | Fraud scoring        |
                     +----------+-----------+
                                |
                                v
                     +----------------------+
                     |        LOAD          |
                     | Upsert cleaned data  |
                     | into PostgreSQL      |
                     +----------+-----------+
                                |
                                v
               +----------------------------------+
               | PostgreSQL (Docker Container)    |
               |----------------------------------|
               | raw_transactions                 |
               | transactions                     |
               | fraud_flags                      |
               | pipeline_logs                    |
               +---------------+------------------+
                               |
                               v
               +----------------------------------+
               | Streamlit Dashboard              |
               |----------------------------------|
               | • Transaction Trends             |
               | • Fraud Rate                     |
               | • Hourly Fraud Heatmap           |
               | • Top Risk Transactions          |
               | • Amount Distribution            |
               +----------------------------------+
```

---

# Features

- Chunked CSV extraction using Pandas (`chunksize`) for scalable data ingestion.
- Staging-to-clean ETL architecture following production data engineering practices.
- Data cleaning, duplicate removal, null handling, and feature engineering.
- Rule-based fraud risk scoring.
- Idempotent data loading using PostgreSQL upserts (`ON CONFLICT DO UPDATE`).
- ETL pipeline logging for monitoring execution.
- Interactive analytics dashboard using Streamlit and Plotly.
- Dockerized PostgreSQL database.

---

# Tech Stack

- Python
- Pandas
- PostgreSQL
- SQLAlchemy
- psycopg2
- Docker
- Streamlit
- Plotly
- python-dotenv

---

# Project Structure

```text
bank-etl-pipeline/
│
├── dags/
│   └── etl_dag.py
│
├── dashboard/
│   └── app.py
│
├── data/
│   └── transactions.csv
│
├── extract/
│   └── extract.py
│
├── transform/
│   └── transform.py
│
├── load/
│   └── load.py
│
├── pipeline/
│   └── run_pipeline.py
│
├── sql/
│   └── schema.sql
│
├── tests/
│   └── test_transform.py
│
├── utils/
│   ├── db.py
│   └── logger.py
│
├── README.md
└── requirements.txt
```

---

# Dataset

This project uses the **Credit Card Fraud Detection** dataset from Kaggle.

Download:

https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud

Place the downloaded file as:

```text
data/transactions.csv
```

---

# Setup

## 1. Clone the Repository

```bash
git clone https://github.com/yourusername/bank-etl-pipeline.git
cd bank-etl-pipeline
```

---

## 2. Create Virtual Environment

### Windows

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Linux/macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## 3. Start PostgreSQL with Docker

```bash
docker run --name bank-postgres ^
-e POSTGRES_PASSWORD=1234 ^
-p 5432:5432 ^
-d postgres
```

---

## 4. Create Database

```bash
docker exec -it bank-postgres psql -U postgres
```

Inside PostgreSQL:

```sql
CREATE DATABASE bank_fraud;
```

Exit:

```sql
\q
```

---

## 5. Create Database Schema

```bash
docker exec -i bank-postgres psql -U postgres -d bank_fraud < sql/schema.sql
```

**PowerShell users:**

```powershell
Get-Content .\sql\schema.sql | docker exec -i bank-postgres psql -U postgres -d bank_fraud
```

---

## 6. Configure Environment Variables

Create a `.env` file.

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=bank_fraud
DB_USER=postgres
DB_PASSWORD=1234
```

---

## 7. Run the ETL Pipeline

```bash
python pipeline/run_pipeline.py
```

---

## 8. Launch Dashboard

```bash
streamlit run dashboard/app.py
```

---

# Dashboard

The dashboard includes:

- Total Transactions
- Fraud Transactions
- Fraud Rate
- Transaction Trend
- Hourly Fraud Distribution
- Amount Distribution
- Top Risk Transactions
- Fraud Risk Score Distribution

---

# ETL Workflow

```text
transactions.csv
      │
      ▼
Extract
      │
      ▼
raw_transactions
      │
      ▼
Transform
      │
      ▼
transactions
      │
      ▼
fraud_flags
      │
      ▼
Dashboard
```

---

# Future Improvements

- Apache Airflow orchestration
- Kafka streaming pipeline
- Machine Learning fraud detection model
- CI/CD with GitHub Actions
- Docker Compose
- Unit and integration testing
- Data validation using Great Expectations

---

# Author

**Sakshi Gund**

AI & Data Engineering Projects
