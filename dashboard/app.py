import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
import pandas as pd
import plotly.express as px
from utils.db import get_engine

st.set_page_config(page_title="Bank Transaction Fraud Dashboard", layout="wide")

engine = get_engine()

@st.cache_data(ttl=60)
def load_data():
    transactions = pd.read_sql("SELECT * FROM transactions", engine)
    flags = pd.read_sql("SELECT * FROM fraud_flags", engine)
    runs = pd.read_sql("SELECT * FROM pipeline_runs ORDER BY run_at DESC LIMIT 5", engine)
    return transactions, flags, runs

transactions, flags, runs = load_data()

st.title("🏦 Bank Transaction ETL & Fraud Analytics Dashboard")

# --- Top metrics row ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Transactions", f"{len(transactions):,}")
col2.metric("Flagged as Risky", f"{len(flags):,}")
col3.metric("Actual Fraud (ground truth)", f"{transactions['actual_class'].sum():,}")
flag_rate = round(len(flags) / len(transactions) * 100, 2)
col4.metric("Flag Rate", f"{flag_rate}%")

st.divider()

# --- Fraud by hour heatmap ---
st.subheader("Transaction Volume & Fraud Rate by Hour")
hourly = transactions.groupby("transaction_hour").agg(
    total_transactions=("transaction_id", "count"),
    actual_fraud=("actual_class", "sum")
).reset_index()

fig1 = px.bar(hourly, x="transaction_hour", y="total_transactions",
              title="Transaction Volume by Hour of Day",
              labels={"transaction_hour": "Hour", "total_transactions": "Transactions"})
st.plotly_chart(fig1, use_container_width=True)

fig2 = px.line(hourly, x="transaction_hour", y="actual_fraud",
               title="Actual Fraud Cases by Hour of Day",
               labels={"transaction_hour": "Hour", "actual_fraud": "Fraud Cases"},
               markers=True)
st.plotly_chart(fig2, use_container_width=True)

# --- Amount bucket distribution ---
st.subheader("Transaction Amount Distribution")
bucket_counts = transactions["amount_bucket"].value_counts().reset_index()
bucket_counts.columns = ["amount_bucket", "count"]
fig3 = px.pie(bucket_counts, names="amount_bucket", values="count",
              title="Transactions by Amount Bucket")
st.plotly_chart(fig3, use_container_width=True)

# --- Top flagged transactions ---
st.subheader("Top 20 Highest-Risk Flagged Transactions")
top_flags = flags.merge(transactions, on="transaction_id").sort_values("risk_score", ascending=False).head(20)
st.dataframe(top_flags[["transaction_id", "amount", "transaction_hour", "risk_score", "flag_reason", "actual_class"]],
             use_container_width=True)

# --- Pipeline run history ---
st.subheader("Pipeline Run History")
st.dataframe(runs, use_container_width=True)