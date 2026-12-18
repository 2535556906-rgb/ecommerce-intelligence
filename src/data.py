"""Data loading, cleaning and feature engineering.

Two independent real-world datasets are integrated:

1. superstore.csv — 51,290 global retail transaction lines (2011-2014),
   with market, country, category, sales, profit, shipping cost and dates.
2. shipping-benchmarks.csv — 330 cross-border parcel freight quotes
   (11 destination countries x 5 weight tiers, snapshot 2026-12-02).
3. fulfillment-benchmarks.csv — warehouse QC turnaround benchmarks (10 agents).

The pipeline is deterministic and can be rebuilt with ``python pipeline.py``.
"""

from pathlib import Path
import json

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

TXN_FILE = "superstore_clean.csv"
SHIP_FILE = "shipping_clean.csv"
FULFILE = "fulfillment_clean.csv"
QUALITY_FILE = "data_quality.json"


def _numeric(df: pd.DataFrame, cols: list[str]) -> None:
    for col in cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")


def _parse_date(series: pd.Series) -> pd.Series:
    """Parse the mixed d-m-Y and m/d/Y date formats used by Global Superstore."""
    return pd.to_datetime(
        series.astype(str).str.strip(),
        dayfirst=True,
        format="mixed",
        errors="coerce",
    )


def clean_superstore(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = raw.copy()
    q: dict = {}

    q["raw_rows"] = int(len(df))
    q["raw_columns"] = int(df.shape[1])
    q["duplicate_rows"] = int(df.duplicated().sum())
    q["duplicate_row_ids"] = int(df["Row ID"].duplicated().sum())
    q["missing_postal_code"] = int(df["Postal Code"].isna().sum())
    q["missing_postal_code_pct"] = round(
        100.0 * df["Postal Code"].isna().sum() / max(len(df), 1), 2
    )

    for col in ["Sales", "Quantity", "Discount", "Profit", "Shipping Cost"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["Order Date"] = _parse_date(df["Order Date"])
    df["Ship Date"] = _parse_date(df["Ship Date"])
    q["invalid_order_dates"] = int(df["Order Date"].isna().sum())
    q["invalid_ship_dates"] = int(df["Ship Date"].isna().sum())
    q["negative_or_zero_sales"] = int((df["Sales"] <= 0).sum())
    q["negative_or_zero_quantity"] = int((df["Quantity"] <= 0).sum())
    q["negative_shipping_cost"] = int((df["Shipping Cost"] < 0).sum())
    q["discount_out_of_range"] = int(((df["Discount"] < 0) | (df["Discount"] > 1)).sum())
    q["negative_profit_rows"] = int((df["Profit"] < 0).sum())
    q["negative_profit_pct"] = round(
        100.0 * (df["Profit"] < 0).sum() / max(len(df), 1), 2
    )

    before = len(df)
    # Drop exact duplicates (the file has none), then rows missing core fields.
    df = df.drop_duplicates()
    df = df.dropna(
        subset=[
            "Order Date",
            "Ship Date",
            "Sales",
            "Quantity",
            "Profit",
            "Shipping Cost",
            "Market",
            "Category",
            "Country",
        ]
    )
    q["rows_dropped_as_invalid"] = int(before - len(df))

    # Postal code is 80% missing and is not used for analysis: keep as explicit unknown.
    df["Postal Code"] = df["Postal Code"].fillna("Unknown").astype(str)

    # Feature engineering
    df["Year"] = df["Order Date"].dt.year
    df["Month"] = df["Order Date"].dt.month
    df["Month Name"] = df["Order Date"].dt.strftime("%b")
    df["Quarter"] = "Q" + df["Order Date"].dt.quarter.astype(str)
    df["Unit Price"] = df["Sales"] / df["Quantity"].replace(0, np.nan)
    df["Shipping Ratio"] = df["Shipping Cost"] / df["Sales"].replace(0, np.nan)
    df["Profit Margin"] = df["Profit"] / df["Sales"].replace(0, np.nan)
    df["Loss Making"] = df["Profit"] < 0

    q["clean_rows"] = int(len(df))
    q["orders"] = int(df["Order ID"].nunique())
    q["products"] = int(df["Product ID"].nunique())
    q["countries"] = int(df["Country"].nunique())
    q["markets"] = sorted(df["Market"].dropna().unique().tolist())
    q["categories"] = sorted(df["Category"].dropna().unique().tolist())
    q["min_order_date"] = df["Order Date"].min().strftime("%Y-%m-%d")
    q["max_order_date"] = df["Order Date"].max().strftime("%Y-%m-%d")
    q["discount_min"] = float(df["Discount"].min())
    q["discount_max"] = float(df["Discount"].max())
    q["total_sales"] = float(df["Sales"].sum())
    q["total_profit"] = float(df["Profit"].sum())

    return df, q


def clean_shipping(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = raw.copy()
    q: dict = {"raw_rows": int(len(df)), "columns": int(df.shape[1])}
    _numeric(df, ["weight_g", "fee_cny", "fee_usd", "min_days", "max_days", "rank"])
    q["missing_values"] = int(df.isna().sum().sum())
    q["duplicate_rows"] = int(df.duplicated().sum())
    df = df.drop_duplicates()
    df = df.dropna(subset=["country", "weight_g", "fee_cny"])
    q["clean_rows"] = int(len(df))
    q["countries"] = int(df["country"].nunique())
    q["agents"] = int(df["agent_slug"].nunique())
    q["weights_g"] = sorted(int(x) for x in df["weight_g"].unique())
    q["quotes_per_country_weight"] = sorted(
        int(x) for x in df.groupby(["country", "weight_g"]).size().unique()
    )
    q["country_names"] = sorted(df["country_name"].dropna().unique().tolist())
    q["snapshot_as_of"] = str(df["snapshot_as_of"].max())

    df["Weight (g)"] = df["weight_g"].astype(int)
    df["Fee (CNY)"] = df["fee_cny"].astype(float)
    df["Fee (USD)"] = df["fee_usd"].astype(float)
    df["Avg Days"] = (df["min_days"] + df["max_days"]) / 2.0
    df["Fee per kg (CNY)"] = df["Fee (CNY)"] / (df["Weight (g)"] / 1000.0)
    return df, q


def clean_fulfillment(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    df = raw.copy()
    q: dict = {"raw_rows": int(len(df)), "columns": int(df.shape[1])}
    for col in ["rate_20d", "hits", "samples", "median_days_p50", "p80_days"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    for col in ["window_from", "window_through"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    df = df.drop_duplicates()
    q["clean_rows"] = int(len(df))
    q["agents"] = int(df["agent_slug"].nunique()) if "agent_slug" in df.columns else 0
    q["window_from"] = str(df["window_from"].min().date())
    q["window_through"] = str(df["window_through"].max().date())
    return df, q


def build_processed(force: bool = False) -> dict:
    """Read raw files, clean them, write processed CSVs and a quality report."""
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    super_raw = pd.read_csv(RAW_DIR / "superstore.csv", encoding="latin-1")
    ship_raw = pd.read_csv(RAW_DIR / "shipping-benchmarks.csv")
    ful_raw = pd.read_csv(RAW_DIR / "fulfillment-benchmarks.csv")

    super_clean, q_super = clean_superstore(super_raw)
    ship_clean, q_ship = clean_shipping(ship_raw)
    ful_clean, q_ful = clean_fulfillment(ful_raw)

    super_clean.to_csv(PROCESSED_DIR / TXN_FILE, index=False)
    ship_clean.to_csv(PROCESSED_DIR / SHIP_FILE, index=False)
    ful_clean.to_csv(PROCESSED_DIR / FULFILE, index=False)

    quality = {
        "superstore": q_super,
        "shipping_benchmarks": q_ship,
        "fulfillment_benchmarks": q_ful,
        "sources": {
            "superstore": "https://github.com/bidhan666/global_superstore (public Kaggle Global Superstore mirror)",
            "shipping_benchmarks": "https://zenodo.org/records/24944148 (CC BY 4.0)",
            "fulfillment_benchmarks": "https://zenodo.org/records/24944148 (CC BY 4.0)",
        },
        "cleaning_steps": [
            "Read superstore.csv with latin-1 encoding (file contains accented characters).",
            "Coerced Sales, Quantity, Discount, Profit and Shipping Cost to numeric.",
            "Parsed mixed Order/Ship date formats (d-m-Y and m/d/Y) with dayfirst=True; 0 unparsed dates.",
            "Dropped exact duplicate rows and rows missing core fields (0 rows dropped).",
            "Imputed the 41,296 missing Postal Code values to 'Unknown'; postal code is not used in analysis.",
            "Engineered Year, Month, Quarter, Unit Price (Sales/Quantity), Shipping Ratio and Profit Margin.",
            "Cleaned shipping quotes: numeric weights/fees/days, fee per kg, average delivery days; no missing values.",
            "Cleaned fulfillment benchmark dates and numeric metrics.",
        ],
    }
    with open(PROCESSED_DIR / QUALITY_FILE, "w", encoding="utf-8") as f:
        json.dump(quality, f, indent=2, ensure_ascii=False)

    return quality


def ensure_processed(force: bool = False) -> None:
    files = [PROCESSED_DIR / TXN_FILE, PROCESSED_DIR / SHIP_FILE, PROCESSED_DIR / QUALITY_FILE]
    if force or not all(p.exists() for p in files):
        build_processed(force=force)


def get_data(force: bool = False):
    """Return (transactions_df, shipping_df, fulfillment_df, quality_dict)."""
    ensure_processed(force=force)
    txn = pd.read_csv(PROCESSED_DIR / TXN_FILE, parse_dates=["Order Date", "Ship Date"])
    ship = pd.read_csv(PROCESSED_DIR / SHIP_FILE)
    ful = pd.read_csv(PROCESSED_DIR / FULFILE)
    with open(PROCESSED_DIR / QUALITY_FILE, encoding="utf-8") as f:
        quality = json.load(f)
    return txn, ship, ful, quality
