# A/B Testing Dashboard with Statistical Significance
# Uses two-proportion Z test

import streamlit as st
import pandas as pd
from sqlalchemy import create_engine
from scipy.stats import norm
import math

st.set_page_config(
    page_title="A/B Testing Dashboard",
    layout="wide"
)

# Database connection
engine = create_engine("sqlite:///./ab_testing.db")

query = """
SELECT 
    text,
    impressions,
    accepts,
    rejects
FROM headlines
"""
df = pd.read_sql(query, engine)

st.title("A/B Testing Dashboard")

if df.empty or len(df) < 2:
    st.warning("At least two headline variants are required.")
    st.stop()

# Calculate conversion rate
df["conversion_rate"] = df["accepts"] / df["impressions"]
df = df.fillna(0)

# ---------------- BASIC METRICS ----------------
st.subheader("Headline Performance")
st.dataframe(df, use_container_width=True)

st.subheader("Conversion Rate Comparison")
st.bar_chart(df.set_index("text")["conversion_rate"])

# ---------------- STATISTICAL TEST ----------------
st.subheader("Statistical Significance Test")

# Sort by performance
df_sorted = df.sort_values("conversion_rate", ascending=False)

A = df_sorted.iloc[0]
B = df_sorted.iloc[1]

# Extract values
p1 = A["accepts"] / A["impressions"]
p2 = B["accepts"] / B["impressions"]

n1 = A["impressions"]
n2 = B["impressions"]

# Guard condition
if n1 < 30 or n2 < 30:
    st.warning(
        "Not enough data for reliable statistical testing. "
        "Each variant should have at least 30 impressions."
    )
    st.stop()

# Pooled proportion
p_pool = (A["accepts"] + B["accepts"]) / (n1 + n2)

# Standard error
se = math.sqrt(p_pool * (1 - p_pool) * (1/n1 + 1/n2))

# Z score
z_score = (p1 - p2) / se

# One-tailed p-value
p_value = 1 - norm.cdf(z_score)

st.metric("Z Score", round(z_score, 3))
st.metric("P Value", round(p_value, 4))

# ---------------- DECISION ----------------
alpha = 0.05

if p_value < alpha:
    st.success(
        f"Statistically Significant Result ✅\n\n"
        f"'{A['text']}' performs better than '{B['text']}' "
        f"with 95% confidence."
    )
else:
    st.warning(
        "Result is NOT statistically significant ❌\n\n"
        "Observed difference may be due to random chance."
    )
