"""
Telecom West Africa Market — market-sizing model (public demo version)
------------------------------------------------------------------------
This is a representative reconstruction of the methodology used in the
real analysis (9 operators across Senegal, Cote d'Ivoire and Mali).
The real project used proprietary/scraped operator disclosures; this
public version runs on a small synthetic sample (data/operator_kpis_sample.csv)
so the pipeline is fully inspectable and runnable end-to-end, without
exposing sourced figures that weren't originally mine to republish.

Run:
    pip install -r requirements.txt
    python market_model.py

Outputs:
    - Console summary of modeled monthly & annualized revenue by country/operator
    - out/revenue_by_country.png   (bar chart, real numbers from this run)
    - out/chart_data.json          (same numbers, for the live chart on the site)
"""

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(HERE, "data", "operator_kpis_sample.csv")
OUT_DIR = os.path.join(HERE, "out")

# Palette matched to the site's "signal" theme so the exported chart drops
# straight into the case study without looking out of place.
CYAN = "#35e7ff"
VIOLET = "#9d6bff"
INK = "#0d1220"


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["month"])
    return df


def model_revenue(df: pd.DataFrame) -> pd.DataFrame:
    """Monthly revenue per operator = subscribers (in thousands) * ARPU (USD).
    Annualized = monthly * 12. This mirrors the real approach: revenue is
    modeled from subscriber base and ARPU rather than asserted directly,
    since operators don't uniformly disclose revenue at this granularity.
    """
    df = df.copy()
    df["monthly_revenue_usd"] = df["subscribers_k"] * 1000 * df["arpu_usd"]
    df["annualized_revenue_usd"] = df["monthly_revenue_usd"] * 12
    return df


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    latest_month = df["month"].max()
    latest = df[df["month"] == latest_month]
    by_country = (
        latest.groupby("country")["annualized_revenue_usd"]
        .sum()
        .sort_values(ascending=False)
    )
    return by_country


def export_chart(by_country: pd.Series) -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6.4, 4), dpi=160)
    fig.patch.set_facecolor(INK)
    ax.set_facecolor(INK)

    values_m = (by_country / 1_000_000).round(1)
    colors = [CYAN, VIOLET, "#7c8bff"]
    bars = ax.bar(values_m.index, values_m.values, color=colors[: len(values_m)])

    ax.set_ylabel("Annualized revenue (USD, millions)", color="#cfd6ee", fontsize=9)
    ax.set_title(
        "Modeled market revenue by country (latest month, annualized)",
        color="#eef1fb",
        fontsize=11,
        pad=12,
    )
    ax.tick_params(colors="#9aa4c4", labelsize=9)
    for spine in ax.spines.values():
        spine.set_color("#2a3358")
    ax.grid(axis="y", color="#2a3358", linewidth=0.6, alpha=0.6)
    ax.set_axisbelow(True)

    for bar, val in zip(bars, values_m.values):
        ax.annotate(
            f"${val:,.1f}M",
            (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            ha="center",
            va="bottom",
            color="#eef1fb",
            fontsize=9,
            fontweight="bold",
            xytext=(0, 4),
            textcoords="offset points",
        )

    fig.tight_layout()
    png_path = os.path.join(OUT_DIR, "revenue_by_country.png")
    fig.savefig(png_path, facecolor=INK)
    plt.close(fig)

    chart_data = {
        "labels": list(values_m.index),
        "values_millions_usd": [round(float(v), 2) for v in values_m.values],
        "total_millions_usd": round(float(values_m.sum()), 2),
    }
    with open(os.path.join(OUT_DIR, "chart_data.json"), "w") as f:
        json.dump(chart_data, f, indent=2)

    print(f"Wrote {png_path}")
    print(f"Wrote {os.path.join(OUT_DIR, 'chart_data.json')}")


def main() -> None:
    df = load_data()
    modeled = model_revenue(df)
    by_country = summarize(modeled)

    print("Modeled annualized market revenue by country (latest month):")
    for country, revenue in by_country.items():
        print(f"  {country:<16} ${revenue / 1_000_000:,.1f}M")
    print(f"  {'TOTAL':<16} ${by_country.sum() / 1_000_000:,.1f}M")

    export_chart(by_country)


if __name__ == "__main__":
    main()
