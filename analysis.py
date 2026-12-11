"""
analysis.py — Remittance Trends and Their Seasonal Patterns
Title 49, DIU Accounting Research Project.
Data: Bangladesh Bank, Statistics Department, Workers' Remittance table
(bb.org.bd/econdata/wageremitance and premittances.pdf, accessed 2026-12-10).
Period: July 2021 - June 2026, n = 60 monthly observations, million USD.
Run:  python analysis.py
It prints every aggregate used in the paper and saves the three charts
as PNG files in the charts/ folder next to this file.
Tools: NumPy, Pandas, Matplotlib, Seaborn.
"""

import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "remittance_monthly.csv")
CHARTS = os.path.join(HERE, "charts")
os.makedirs(CHARTS, exist_ok=True)

MONTH_ORDER = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
               "Jan", "Feb", "Mar", "Apr", "May", "Jun"]


def load():
    """Load the 60 monthly observations in date order."""
    df = pd.read_csv(CSV, parse_dates=["date"])
    df = df.sort_values("date").reset_index(drop=True)
    return df


def yearly(df):
    """Yearly totals, monthly mean and year-on-year growth (%) by fiscal year."""
    g = df.groupby("fiscal_year")["remittance_million_usd"].agg(
        total="sum", mean="mean", minimum="min", maximum="max")
    g["yoy_growth_pct"] = g["total"].pct_change() * 100
    return g


def monthly_stats(df):
    """Overall monthly mean, median, min, max and standard deviation."""
    x = df["remittance_million_usd"].to_numpy()
    return {
        "n": int(len(x)),
        "total": float(np.sum(x)),
        "mean": float(np.mean(x)),
        "median": float(np.median(x)),
        "min": float(np.min(x)),
        "max": float(np.max(x)),
        "sd_sample": float(np.std(x, ddof=1)),
    }


def seasonal(df):
    """Mean remittance by calendar month (July-June order), 5 years each."""
    s = (df.groupby("month")["remittance_million_usd"]
         .mean().reindex(MONTH_ORDER))
    return s


def chart_monthly_trend(df):
    """Chart (a): monthly trend line, July 2021 - June 2026."""
    fig, ax = plt.subplots(figsize=(10, 4.2))
    sns.lineplot(data=df, x="date", y="remittance_million_usd",
                 ax=ax, marker="o", markersize=3, color="#1f4e79")
    ax.set_title("Monthly Workers' Remittance Inflows to Bangladesh, "
                 "July 2021 - June 2026")
    ax.set_xlabel("Month")
    ax.set_ylabel("Remittance (million USD)")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "chart_a_monthly_trend.png"), dpi=200)
    plt.close(fig)


def chart_yearly_totals(y):
    """Chart (b): yearly totals bar chart, FY2021-22 to FY2025-26."""
    fig, ax = plt.subplots(figsize=(8, 4.2))
    sns.barplot(x=y.index, y="total", data=y.reset_index(),
                ax=ax, color="#2e75b6")
    for i, v in enumerate(y["total"]):
        ax.text(i, v + 700, f"{v:,.0f}", ha="center", fontsize=9)
    ax.set_title("Yearly Workers' Remittance Inflows, FY2021-22 to FY2025-26")
    ax.set_xlabel("Fiscal year (July-June)")
    ax.set_ylabel("Remittance (million USD)")
    ax.set_ylim(0, 40000)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "chart_b_yearly_totals.png"), dpi=200)
    plt.close(fig)


def chart_seasonal(s):
    """Chart (c): average remittance by calendar month (seasonal pattern)."""
    fig, ax = plt.subplots(figsize=(9, 4.2))
    sns.barplot(x=s.index, y=s.values, ax=ax, color="#548235")
    for i, v in enumerate(s.values):
        ax.text(i, v + 60, f"{v:,.0f}", ha="center", fontsize=9)
    ax.set_title("Average Monthly Remittance by Calendar Month, "
                 "July 2021 - June 2026 (5-year mean)")
    ax.set_xlabel("Calendar month")
    ax.set_ylabel("Average remittance (million USD)")
    ax.set_ylim(0, 3000)
    fig.tight_layout()
    fig.savefig(os.path.join(CHARTS, "chart_c_seasonal.png"), dpi=200)
    plt.close(fig)


def main():
    df = load()
    stats = monthly_stats(df)
    y = yearly(df)
    s = seasonal(df)
    march_mean = float(s["Mar"])
    other_mean = float(s.drop("Mar").mean())
    print("Observations (n):", stats["n"])
    print(f"Total Jul 2021-Jun 2026: {stats['total']:,.2f} million USD")
    print(f"Monthly mean: {stats['mean']:,.2f}  median: {stats['median']:,.2f}")
    print(f"Monthly min: {stats['min']:,.2f}  max: {stats['max']:,.2f}  "
          f"SD (sample): {stats['sd_sample']:,.2f}")
    print("\nYearly totals and YoY growth (%):")
    print(y.round(2).to_string())
    print("\nAverage by calendar month:")
    print(s.round(2).to_string())
    print(f"\nMarch mean: {march_mean:,.2f}; other months mean: "
          f"{other_mean:,.2f}; March is "
          f"{(march_mean / other_mean - 1) * 100:.2f}% above the rest.")
    print("Highest month:", df.loc[df["remittance_million_usd"].idxmax()].to_dict())
    print("Lowest month:", df.loc[df["remittance_million_usd"].idxmin()].to_dict())
    chart_monthly_trend(df)
    chart_yearly_totals(y)
    chart_seasonal(s)
    print("\nCharts saved in:", CHARTS)


if __name__ == "__main__":
    main()
