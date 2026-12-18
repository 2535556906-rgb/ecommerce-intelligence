"""Analysis helpers for the Cross-Border E-commerce Intelligence dashboard.

All metrics are computed from the cleaned DataFrames in ``data/processed``.
"""

import numpy as np
import pandas as pd


# ---------------------------------------------------------------------------
# KPI helpers
# ---------------------------------------------------------------------------
def kpis(df: pd.DataFrame) -> dict:
    sales = float(df["Sales"].sum())
    profit = float(df["Profit"].sum())
    orders = int(df["Order ID"].nunique())
    shipping = float(df["Shipping Cost"].sum())
    return {
        "sales": sales,
        "profit": profit,
        "margin": profit / sales if sales else np.nan,
        "orders": orders,
        "aov": sales / orders if orders else np.nan,
        "avg_discount": float(df["Discount"].mean()) if len(df) else np.nan,
        "shipping_cost": shipping,
        "shipping_ratio": shipping / sales if sales else np.nan,
        "rows": int(len(df)),
        "units": int(df["Quantity"].sum()),
    }


def group_summary(df: pd.DataFrame, col: str) -> pd.DataFrame:
    """Sales/profit/margin summary for a dimension (Market, Category, ...)."""
    g = (
        df.groupby(col)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
            Quantity=("Quantity", "sum"),
            ShippingCost=("Shipping Cost", "sum"),
            AvgDiscount=("Discount", "mean"),
            MedianUnitPrice=("Unit Price", "median"),
        )
        .reset_index()
    )
    g["Profit Margin"] = g["Profit"] / g["Sales"].replace(0, np.nan)
    g["Shipping Ratio"] = g["ShippingCost"] / g["Sales"].replace(0, np.nan)
    g["Sales Share %"] = g["Sales"] / df["Sales"].sum() * 100 if df["Sales"].sum() else np.nan
    return g


def _growth(df: pd.DataFrame, col: str, base_year: int = 2011, end_year: int = 2014) -> pd.DataFrame:
    """CAGR between base_year and end_year; NaN when either year is absent."""
    pivot = df.pivot_table(index=col, columns="Year", values="Sales", aggfunc="sum")
    result = pd.DataFrame({col: pivot.index})
    result[f"Sales {base_year}"] = pivot[base_year].values if base_year in pivot.columns else np.nan
    result[f"Sales {end_year}"] = pivot[end_year].values if end_year in pivot.columns else np.nan
    if base_year in pivot.columns and end_year in pivot.columns:
        result["CAGR"] = (
            (pivot[end_year] / pivot[base_year]) ** (1.0 / (end_year - base_year)) - 1
        ).values
    else:
        result["CAGR"] = np.nan
    return result


def market_table(df: pd.DataFrame) -> pd.DataFrame:
    t = group_summary(df, "Market")
    t = t.merge(_growth(df, "Market"), on="Market", how="left")
    return t.sort_values("Sales", ascending=False)


def category_table(df: pd.DataFrame) -> pd.DataFrame:
    t = group_summary(df, "Category")
    t = t.merge(_growth(df, "Category"), on="Category", how="left")
    return t.sort_values("Sales", ascending=False)


def subcategory_table(df: pd.DataFrame) -> pd.DataFrame:
    g = (
        df.groupby(["Sub-Category", "Category"])
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
            Quantity=("Quantity", "sum"),
        )
        .reset_index()
    )
    g["Profit Margin"] = g["Profit"] / g["Sales"].replace(0, np.nan)
    g["Sales Share %"] = g["Sales"] / df["Sales"].sum() * 100
    return g.sort_values("Sales", ascending=False)


def top_products(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    g = (
        df.groupby(["Product Name", "Category"])
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"), Quantity=("Quantity", "sum"))
        .reset_index()
    )
    g["Profit Margin"] = g["Profit"] / g["Sales"].replace(0, np.nan)
    return g.sort_values("Sales", ascending=False).head(n)


def top_countries(df: pd.DataFrame, n: int = 10) -> pd.DataFrame:
    g = (
        df.groupby(["Country", "Market"])
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .reset_index()
    )
    g["Profit Margin"] = g["Profit"] / g["Sales"].replace(0, np.nan)
    return g.sort_values("Sales", ascending=False).head(n)


def unit_price_matrix(df: pd.DataFrame) -> pd.DataFrame:
    return df.pivot_table(index="Market", columns="Category", values="Unit Price", aggfunc="median")


# ---------------------------------------------------------------------------
# Discounts and seasonality
# ---------------------------------------------------------------------------
def discount_bands(df: pd.DataFrame) -> pd.DataFrame:
    d = df.copy()
    bins = [-0.001, 0.0, 0.1, 0.2, 0.5, 1.0]
    labels = ["0%", "0-10%", "10-20%", "20-50%", "50%+"]
    d["Discount Band"] = pd.cut(d["Discount"], bins=bins, labels=labels)
    g = (
        d.groupby("Discount Band", observed=True)
        .agg(
            Sales=("Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
            OrderLines=("Row ID", "size"),
        )
        .reset_index()
    )
    g["Profit Margin"] = g["Profit"] / g["Sales"].replace(0, np.nan)
    g["Sales Share %"] = g["Sales"] / d["Sales"].sum() * 100
    return g


def monthly_by_year(df: pd.DataFrame) -> pd.DataFrame:
    g = (
        df.groupby(["Year", "Month"])
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .reset_index()
    )
    return g


def monthly_totals(df: pd.DataFrame) -> pd.DataFrame:
    g = (
        df.groupby("Month")
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .reindex(range(1, 13), fill_value=0)
        .reset_index()
    )
    g["Sales Share %"] = g["Sales"] / g["Sales"].sum() * 100 if g["Sales"].sum() else 0
    g["Seasonal Index"] = g["Sales Share %"] / (100.0 / 12.0)
    return g


def quarter_share(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("Quarter").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).reset_index()
    g["Share %"] = g["Sales"] / g["Sales"].sum() * 100
    return g


# ---------------------------------------------------------------------------
# Shipping benchmarks
# ---------------------------------------------------------------------------
def shipping_weight_table(ship: pd.DataFrame) -> pd.DataFrame:
    g = (
        ship.groupby("Weight (g)")
        .agg(
            Quotes=("Fee (CNY)", "size"),
            AvgFee=("Fee (CNY)", "mean"),
            MedianFee=("Fee (CNY)", "median"),
            AvgFeePerKg=("Fee per kg (CNY)", "mean"),
            AvgMinDays=("min_days", "mean"),
            AvgMaxDays=("max_days", "mean"),
            AvgDays=("Avg Days", "mean"),
        )
        .reset_index()
        .rename(
            columns={
                "AvgFee": "Avg Fee (CNY)",
                "MedianFee": "Median Fee (CNY)",
                "AvgFeePerKg": "Avg Fee per kg (CNY)",
                "AvgMinDays": "Avg Min Days",
                "AvgMaxDays": "Avg Max Days",
                "AvgDays": "Avg Delivery Days",
            }
        )
    )
    return g.sort_values("Weight (g)")


def shipping_country_table(ship: pd.DataFrame) -> pd.DataFrame:
    g = (
        ship.groupby(["country", "country_name"])
        .agg(
            Quotes=("Fee (CNY)", "size"),
            AvgFee=("Fee (CNY)", "mean"),
            MinFee=("Fee (CNY)", "min"),
            MaxFee=("Fee (CNY)", "max"),
            AvgFeePerKg=("Fee per kg (CNY)", "mean"),
            AvgMinDays=("min_days", "mean"),
            AvgMaxDays=("max_days", "mean"),
        )
        .reset_index()
        .rename(
            columns={
                "country_name": "Country",
                "AvgFee": "Avg Fee (CNY)",
                "MinFee": "Min Fee (CNY)",
                "MaxFee": "Max Fee (CNY)",
                "AvgFeePerKg": "Avg Fee per kg (CNY)",
                "AvgMinDays": "Avg Min Days",
                "AvgMaxDays": "Avg Max Days",
            }
        )
    )
    return g.sort_values("Avg Fee (CNY)")


def weight_regression(ship: pd.DataFrame) -> dict:
    x = ship["Weight (g)"].to_numpy(dtype=float)
    y = ship["Fee (CNY)"].to_numpy(dtype=float)
    if len(x) < 2:
        return {"slope": np.nan, "intercept": np.nan, "r2": np.nan, "log_elasticity": np.nan, "log_r2": np.nan}
    slope, intercept = np.polyfit(x, y, 1)
    r = np.corrcoef(x, y)[0, 1] if np.std(x) > 0 and np.std(y) > 0 else np.nan
    mask = (x > 0) & (y > 0)
    lx, ly = np.log(x[mask]), np.log(y[mask])
    if len(lx) >= 2 and np.std(lx) > 0:
        log_slope, _ = np.polyfit(lx, ly, 1)
        log_r = np.corrcoef(lx, ly)[0, 1]
        log_r2 = log_r ** 2
    else:
        log_slope, log_r2 = np.nan, np.nan
    return {
        "slope": float(slope),
        "intercept": float(intercept),
        "r2": float(r ** 2) if not np.isnan(r) else np.nan,
        "log_elasticity": float(log_slope) if not np.isnan(log_slope) else np.nan,
        "log_r2": float(log_r2) if not np.isnan(log_r2) else np.nan,
    }


def fulfillment_table(ful: pd.DataFrame) -> pd.DataFrame:
    cols = [
        "agent_name",
        "agent_slug",
        "rate_20d",
        "hits",
        "samples",
        "median_days_p50",
        "p80_days",
        "window_from",
        "window_through",
    ]
    present = [c for c in cols if c in ful.columns]
    t = ful[present].copy()
    if "rate_20d" in t.columns:
        t["rate_20d"] = t["rate_20d"] * 100
    return t.sort_values("median_days_p50")


# ---------------------------------------------------------------------------
# Priority scoring (used for the final recommendation)
# ---------------------------------------------------------------------------
def _minmax(series: pd.Series, invert: bool = False) -> pd.Series:
    lo, hi = series.min(), series.max()
    if pd.isna(lo) or pd.isna(hi) or hi == lo:
        return pd.Series(0.5, index=series.index)
    return (hi - series) / (hi - lo) if invert else (series - lo) / (hi - lo)


def market_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Rank markets: scale 35%, growth 25%, margin 25%, shipping efficiency 15%."""
    t = market_table(df)
    t["Scale"] = t["Sales"] / t["Sales"].max()
    t["Growth"] = _minmax(t["CAGR"])
    t["Margin"] = _minmax(t["Profit Margin"])
    t["Logistics"] = _minmax(t["Shipping Ratio"], invert=True)
    t["Priority Score"] = (
        0.35 * t["Scale"] + 0.25 * t["Growth"] + 0.25 * t["Margin"] + 0.15 * t["Logistics"]
    ) * 100
    return t.sort_values("Priority Score", ascending=False)


def category_scores(df: pd.DataFrame) -> pd.DataFrame:
    """Rank categories: scale 30%, growth 25%, margin 30%, discount discipline 15%."""
    t = category_table(df)
    t["Scale"] = t["Sales"] / t["Sales"].max()
    t["Growth"] = _minmax(t["CAGR"])
    t["Margin"] = _minmax(t["Profit Margin"])
    t["Discount Discipline"] = _minmax(t["AvgDiscount"], invert=True)
    t["Priority Score"] = (
        0.30 * t["Scale"] + 0.25 * t["Growth"] + 0.30 * t["Margin"] + 0.15 * t["Discount Discipline"]
    ) * 100
    return t.sort_values("Priority Score", ascending=False)
