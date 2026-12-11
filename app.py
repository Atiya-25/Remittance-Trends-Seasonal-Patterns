"""
app.py — Streamlit dashboard: Remittance Trends and Their Seasonal Patterns
Title 49, DIU Accounting Research Project.
Data: Bangladesh Bank, Statistics Department, Workers' Remittance table,
July 2021 - June 2026, n = 60 monthly observations, million USD.
Run locally:  streamlit run app.py
Deploy: upload this folder to GitHub, then deploy from GitHub on
Streamlit Community Cloud (app.py is the entry point).
Tools: NumPy, Pandas, Matplotlib, Seaborn, Streamlit.
"""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

MONTH_ORDER = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
               "Jan", "Feb", "Mar", "Apr", "May", "Jun"]


@st.cache_data
def load_data():
    df = pd.read_csv("remittance_monthly.csv", parse_dates=["date"])
    return df.sort_values("date").reset_index(drop=True)


df = load_data()

st.set_page_config(page_title="Remittance Trends — Bangladesh",
                   layout="wide")
st.title("Remittance Trends and Their Seasonal Patterns")
st.write("Workers' remittance inflows to Bangladesh, July 2021 - June 2026")
st.write("Source: Bangladesh Bank, Statistics Department, Workers' "
         "Remittance table. Affiliation: Daffodil International University.")
st.write("Research question: How have workers' remittance inflows to "
         "Bangladesh trended and varied by month between July 2021 and "
         "June 2026, and is there a seasonal pattern?")

# --- Sidebar filter -------------------------------------------------------
years = ["All"] + sorted(df["fiscal_year"].unique().tolist())
choice = st.sidebar.selectbox("Fiscal year", years)
view = df if choice == "All" else df[df["fiscal_year"] == choice]

# --- KPI cards ------------------------------------------------------------
values = view["remittance_million_usd"].to_numpy()
col1, col2, col3, col4 = st.columns(4)
col1.metric("Observations (n)", len(values))
col2.metric("Total (million USD)", f"{np.sum(values):,.2f}")
col3.metric("Monthly mean (million USD)", f"{np.mean(values):,.2f}")
col4.metric("Highest month (million USD)", f"{np.max(values):,.2f}")

# --- Chart (a): monthly trend ---------------------------------------------
st.subheader("Monthly trend, July 2021 - June 2026")
fig, ax = plt.subplots(figsize=(10, 4.2))
sns.lineplot(data=view, x="date", y="remittance_million_usd",
             ax=ax, marker="o", markersize=3, color="#1f4e79")
ax.set_title("Monthly Workers' Remittance Inflows to Bangladesh, "
             "July 2021 - June 2026")
ax.set_xlabel("Month")
ax.set_ylabel("Remittance (million USD)")
ax.grid(True, alpha=0.3)
st.pyplot(fig)
st.write("Interpretation: inflows rise over the five years, from a monthly "
         "mean of 1,752.64 million USD in FY2021-22 to 2,965.78 million USD "
         "in FY2025-26, with sharp peaks in March 2025 and March 2026.")

# --- Chart (b): yearly totals ----------------------------------------------
st.subheader("Yearly totals by fiscal year")
yearly = (df.groupby("fiscal_year")["remittance_million_usd"]
          .sum().reset_index())
fig, ax = plt.subplots(figsize=(8, 4.2))
sns.barplot(data=yearly, x="fiscal_year",
            y="remittance_million_usd", ax=ax, color="#2e75b6")
for i, v in enumerate(yearly["remittance_million_usd"]):
    ax.text(i, v + 700, f"{v:,.0f}", ha="center", fontsize=9)
ax.set_title("Yearly Workers' Remittance Inflows, FY2021-22 to FY2025-26")
ax.set_xlabel("Fiscal year (July-June)")
ax.set_ylabel("Remittance (million USD)")
ax.set_ylim(0, 40000)
st.pyplot(fig)
st.write("Interpretation: every fiscal year is higher than the one before. "
         "The largest jump is FY2024-25 (+26.83%), followed by FY2025-26 "
         "(+17.35%). Total inflows grow 69.22% over the five years.")

# --- Chart (c): seasonal pattern -------------------------------------------
st.subheader("Seasonal pattern: average by calendar month")
seasonal = (df.groupby("month")["remittance_million_usd"]
            .mean().reindex(MONTH_ORDER).reset_index())
fig, ax = plt.subplots(figsize=(9, 4.2))
sns.barplot(data=seasonal, x="month",
            y="remittance_million_usd", ax=ax, color="#548235")
for i, v in enumerate(seasonal["remittance_million_usd"]):
    ax.text(i, v + 60, f"{v:,.0f}", ha="center", fontsize=9)
ax.set_title("Average Monthly Remittance by Calendar Month, "
             "July 2021 - June 2026 (5-year mean)")
ax.set_xlabel("Calendar month")
ax.set_ylabel("Average remittance (million USD)")
ax.set_ylim(0, 3000)
st.pyplot(fig)
st.write("Interpretation: March has the highest 5-year average "
         "(2,585.42 million USD), 18.95% above the average of the other "
         "eleven months; September is lowest (1,938.07 million USD). The "
         "March peaks coincide with the Ramadan/Eid period in 2025 and "
         "2026, which is a plausible seasonal explanation, not proven "
         "causation.")

st.write("Data: remittance_monthly.csv (60 rows). Period: July 2021 - "
         "June 2026. Figures are in million USD. Bangladesh Bank figures "
         "may be provisional and are subject to revision.")
