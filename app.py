"""Cross-Border E-commerce Intelligence — Streamlit dashboard.

Run locally:
    streamlit run app.py
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import analysis as A
from src.data import get_data

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Cross-Border E-commerce Intelligence",
    layout="wide",
    initial_sidebar_state="expanded",
)

INK = "#1d1d1f"
MUTED = "#6e6e73"
TEAL = "#0071e3"
NAVY = "#1d1d1f"
GOLD = "#ff9f0a"
CORAL = "#d70015"
BLUE = "#5e5ce6"
GREEN = "#248a3d"
PALETTE = ["#0071e3", "#34c759", "#ff9f0a", "#5e5ce6", "#ff375f", "#64d2ff", "#8e8e93"]
FONT = '-apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", "Segoe UI", sans-serif'

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

st.markdown(
    """
<style>
:root {
  --bg: #f5f5f7;
  --surface: #ffffff;
  --ink: #1d1d1f;
  --muted: #6e6e73;
  --tertiary: #86868b;
  --hairline: #d2d2d7;
  --accent: #0071e3;
  --font: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", "Segoe UI", sans-serif;
}
html, body, [class*="css"] { font-family: var(--font); }
.stApp { background: var(--bg); color: var(--ink); }
.block-container { padding-top: 24px; padding-bottom: 64px; max-width: 1320px; }
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stToolbar"] { display: none; }
section[data-testid="stSidebar"] { background: var(--surface); border-right: 1px solid var(--hairline); }
section[data-testid="stSidebar"] > div { padding-top: 1.1rem; }
.side-brand { font-size: 1.05rem; font-weight: 650; letter-spacing: -0.02em; color: var(--ink); }
.hero { padding: 4px 0 2px 0; margin-bottom: 8px; background: transparent; border: none; border-radius: 0; box-shadow: none; color: var(--ink); }
.hero-title { font-size: 2.15rem; font-weight: 700; letter-spacing: -0.035em; line-height: 1.12; }
.hero-sub { font-size: 0.98rem; color: var(--muted); margin-top: 8px; max-width: 78ch; line-height: 1.5; }
.metric-strip {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(165px, 1fr));
  gap: 1px;
  background: #e5e5ea;
  border: 1px solid var(--hairline);
  border-radius: 12px;
  overflow: hidden;
  margin: 8px 0 18px 0;
}
.metric-item { background: var(--surface); padding: 14px 16px 13px 16px; min-height: 88px; }
.metric-label { font-size: 0.72rem; color: var(--muted); font-weight: 500; }
.metric-value {
  font-size: 1.35rem; font-weight: 650; color: var(--ink); letter-spacing: -0.02em;
  margin-top: 2px; line-height: 1.25; font-variant-numeric: tabular-nums;
}
.metric-sub { font-size: 0.72rem; color: var(--tertiary); margin-top: 2px; }
.insight {
  background: transparent; border: none; border-top: 1px solid var(--hairline);
  border-radius: 0; padding: 12px 0 0 0; margin: 10px 0 18px 0;
  color: var(--ink); font-size: 0.9rem; line-height: 1.6; max-width: 92ch;
}
.warn-box {
  background: transparent; border: none; border-top: 1px solid var(--hairline);
  border-radius: 0; padding: 12px 0 0 0; margin: 10px 0 18px 0;
  color: var(--ink); font-size: 0.9rem; line-height: 1.65; max-width: 92ch;
}
.rec-card {
  background: transparent; border: none; border-top: 1px solid var(--hairline);
  border-radius: 0; padding: 16px 0 14px 0; margin: 0; box-shadow: none;
}
.rec-title { font-size: 1.0rem; font-weight: 650; color: var(--ink); letter-spacing: -0.015em; margin-bottom: 4px; }
.rec-body { font-size: 0.9rem; color: var(--ink); line-height: 1.62; max-width: 92ch; }
.src-card {
  background: transparent; border: none; border-top: 1px solid var(--hairline);
  border-radius: 0; padding: 12px 0 0 0; height: auto; box-shadow: none;
}
.src-name { font-weight: 650; color: var(--ink); font-size: 0.92rem; }
.src-meta { color: var(--muted); font-size: 0.78rem; margin: 3px 0 6px 0; }
.src-desc { color: var(--muted); font-size: 0.82rem; line-height: 1.55; }
h1, h2, h3 { color: var(--ink); font-family: var(--font); }
h3 { font-size: 1.15rem; font-weight: 650; letter-spacing: -0.02em; }
.stTabs [data-baseweb="tab-list"] { gap: 20px; border-bottom: 1px solid var(--hairline); }
.stTabs [data-baseweb="tab"] {
  background: transparent; padding: 10px 0; font-size: 0.9rem; color: var(--muted); border-radius: 0;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] { color: var(--ink); }
.stTabs [data-baseweb="tab-highlight"] { background: var(--accent); height: 2px; }
.stTabs [data-baseweb="tab-border"] { display: none; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px; border-radius: 4px; }
::selection { background: #cfe5ff; }
@media (max-width: 768px) {
  .hero-title { font-size: 1.7rem; }
  .block-container { padding-left: 16px; padding-right: 16px; }
}
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------------------
# Data + helpers
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_all():
    return get_data()


txn_full, ship_full, ful_full, quality = load_all()


def money(v) -> str:
    return "—" if pd.isna(v) else f"${v:,.0f}"


def pct(v, d: int = 1) -> str:
    return "—" if pd.isna(v) else f"{v * 100:.{d}f}%"


def metric_strip(items: list[tuple[str, str, str]]) -> None:
    """Render a single continuous metrics surface (not a grid of floating cards)."""
    cells = "".join(
        f'<div class="metric-item"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div><div class="metric-sub">{sub}</div></div>'
        for label, value, sub in items
    )
    st.markdown(f'<div class="metric-strip">{cells}</div>', unsafe_allow_html=True)


def insight(text: str) -> None:
    st.markdown(f'<div class="insight">{text}</div>', unsafe_allow_html=True)


def chart(fig, height: int = 370) -> None:
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=8, r=8, t=48, b=8),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        legend_title_text="",
        font=dict(family=FONT, color=INK, size=12),
        title_font=dict(size=15, color=INK),
        colorway=PALETTE,
    )
    fig.update_xaxes(showgrid=False, zeroline=False, linecolor="#d2d2d7")
    fig.update_yaxes(showgrid=True, gridcolor="rgba(60,60,67,0.10)", zeroline=False, linecolor="#d2d2d7")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


# ---------------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="side-brand">E-commerce intelligence</div>', unsafe_allow_html=True)
    st.caption("Cross-border market and logistics view")
    st.divider()
    st.markdown("**Filters**")
    ALL_MARKETS = sorted(txn_full["Market"].dropna().unique().tolist())
    ALL_CATEGORIES = sorted(txn_full["Category"].dropna().unique().tolist())
    ALL_MODES = sorted(txn_full["Ship Mode"].dropna().unique().tolist())
    ALL_YEARS = sorted(int(y) for y in txn_full["Year"].dropna().unique().tolist())

    sel_markets = st.multiselect("Market", ALL_MARKETS, default=ALL_MARKETS)
    sel_categories = st.multiselect("Category", ALL_CATEGORIES, default=ALL_CATEGORIES)
    sel_modes = st.multiselect("Ship Mode", ALL_MODES, default=ALL_MODES)
    sel_years = st.multiselect("Year", ALL_YEARS, default=ALL_YEARS)
    st.caption("Applies to transaction views. The shipping benchmark has its own selector.")
    st.divider()
    st.markdown("**Datasets**")
    st.caption("Global Superstore: 51,290 lines, 2011–2014")
    st.caption("Zenodo #24944148: 330 parcel quotes, 2026-12-02")
    st.caption("Zenodo #24944148: warehouse QC fulfillment benchmarks")

if not sel_markets or not sel_categories or not sel_modes or not sel_years:
    st.warning("Select at least one value in each sidebar filter.")
    st.stop()

mask = (
    txn_full["Market"].isin(sel_markets)
    & txn_full["Category"].isin(sel_categories)
    & txn_full["Ship Mode"].isin(sel_modes)
    & txn_full["Year"].isin(sel_years)
)
df = txn_full[mask].copy()
if df.empty:
    st.warning("No transactions match the current filters.")
    st.stop()

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    """
<div class="hero">
  <div class="hero-title">Cross-Border E-commerce Intelligence</div>
  <div class="hero-sub">From global retail transactions and real cross-border parcel quotes to market, product and logistics decisions.</div>
</div>
""",
    unsafe_allow_html=True,
)

tab_overview, tab_markets, tab_products, tab_shipping, tab_seasonal, tab_quality, tab_recs = st.tabs(
    ["Overview", "Markets", "Products & Pricing", "Shipping & Weight", "Seasonality", "Data & Quality", "Recommendations"]
)

# ===========================================================================
# TAB 1 — OVERVIEW
# ===========================================================================
with tab_overview:
    k = A.kpis(df)
    metric_strip(
        [
            ("Revenue", money(k["sales"]), f"{k['rows']:,} order lines"),
            ("Profit", money(k["profit"]), f"margin {pct(k['margin'])}"),
            ("Orders", f"{k['orders']:,}", f"AOV {money(k['aov'])}"),
            ("Units sold", f"{k['units']:,}", "all filtered categories"),
            ("Avg discount", pct(k["avg_discount"]), "transaction-level"),
            ("Shipping / sales", pct(k["shipping_ratio"]), f"{money(k['shipping_cost'])} freight"),
        ]
    )

    st.write("")
    mkt = A.market_table(df)
    cat = A.category_table(df)

    c1, c2 = st.columns([1.35, 1])
    with c1:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=mkt["Market"], y=mkt["Sales"], name="Sales", marker_color=TEAL))
        fig.add_trace(go.Bar(x=mkt["Market"], y=mkt["Profit"], name="Profit", marker_color=GOLD))
        fig.update_layout(barmode="group", title="Market performance: sales vs profit")
        chart(fig)
    with c2:
        fig = px.pie(
            cat,
            names="Category",
            values="Sales",
            hole=0.58,
            title="Category sales mix",
            color_discrete_sequence=PALETTE,
        )
        fig.update_traces(textinfo="percent+label")
        chart(fig)

    top_m = mkt.iloc[0]
    top_c = cat.iloc[0]
    insight(
        f"<b>Selection read-out:</b> <b>{top_m['Market']}</b> is the largest selected market "
        f"({pct(top_m['Sales Share %'] / 100)} of sales, margin {pct(top_m['Profit Margin'])}). "
        f"<b>{top_c['Category']}</b> leads product sales ({pct(top_c['Sales Share %'] / 100)}), "
        f"and the selection contributes <b>{pct(k['shipping_ratio'])}</b> of revenue to shipping — "
        "freight is a material cost lever, not a rounding item."
    )

    c1, c2 = st.columns([1.25, 1])
    with c1:
        yearly = df.groupby("Year").agg(Sales=("Sales", "sum"), Profit=("Profit", "sum")).reset_index()
        fig = px.bar(yearly, x="Year", y="Sales", title="Revenue by year", color_discrete_sequence=[TEAL])
        fig.add_trace(
            go.Scatter(
                x=yearly["Year"],
                y=yearly["Profit"],
                name="Profit",
                mode="lines+markers",
                line=dict(color=GOLD, width=3),
                yaxis="y2",
            )
        )
        fig.update_layout(
            yaxis=dict(title="Sales ($)"),
            yaxis2=dict(title="Profit ($)", overlaying="y", side="right", showgrid=False),
            xaxis=dict(dtick=1),
        )
        chart(fig)
    with c2:
        tc = A.top_countries(df, 10)
        fig = px.bar(
            tc.sort_values("Sales"),
            x="Sales",
            y="Country",
            color="Market",
            orientation="h",
            title="Top 10 countries by sales",
            color_discrete_sequence=PALETTE,
        )
        fig.update_layout(yaxis_title="")
        chart(fig)

# ===========================================================================
# TAB 2 — MARKETS
# ===========================================================================
with tab_markets:
    st.subheader("Which overseas markets offer the best opportunity?")
    st.caption("Market metrics are computed for the full 2011–2014 dataset so the growth columns are always comparable.")
    ms = A.market_table(txn_full)
    show = ms.copy()
    show["CAGR %"] = show["CAGR"] * 100
    show["Profit Margin %"] = show["Profit Margin"] * 100
    show["Shipping Ratio %"] = show["Shipping Ratio"] * 100
    show["Avg Discount %"] = show["AvgDiscount"] * 100
    show = show[
        [
            "Market",
            "Sales",
            "Sales Share %",
            "Profit",
            "Profit Margin %",
            "CAGR %",
            "Shipping Ratio %",
            "Avg Discount %",
            "MedianUnitPrice",
            "Orders",
        ]
    ].rename(columns={"MedianUnitPrice": "Median unit price ($)"})
    st.dataframe(show.round(2), use_container_width=True, hide_index=True)

    c1, c2 = st.columns([1.2, 1])
    with c1:
        fig = px.scatter(
            ms,
            x="CAGR",
            y="Profit Margin",
            size="Sales",
            color="Market",
            hover_name="Market",
            hover_data={"Sales": ":,.0f", "Profit": ":,.0f", "CAGR": ":.1%", "Profit Margin": ":.1%"},
            size_max=62,
            title="Market opportunity: growth vs margin (bubble = sales)",
            color_discrete_sequence=PALETTE,
        )
        fig.update_xaxes(tickformat=".0%", title="Sales CAGR 2011–2014")
        fig.update_yaxes(tickformat=".0%", title="Profit margin")
        chart(fig)
    with c2:
        price = A.unit_price_matrix(txn_full).round(1)
        fig = px.imshow(
            price,
            text_auto=".1f",
            aspect="auto",
            color_continuous_scale="Teal",
            title="Median unit price ($) by market × category",
        )
        fig.update_xaxes(title="")
        fig.update_yaxes(title="")
        chart(fig)

    top_ms = ms.iloc[0]
    insight(
        f"<b>Insight:</b> <b>{top_ms['Market']}</b> has the strongest combination of scale, growth and margin "
        f"(CAGR {pct(top_ms['CAGR'])}, margin {pct(top_ms['Profit Margin'])}), while "
        f"<b>EMEA</b> grows but earns only ~5% margin and should not be scaled on volume alone. "
        "Price levels differ sharply across markets, so a single global pricing strategy leaves money on the table."
    )

    st.markdown("**Top 10 countries by sales**")
    tc = A.top_countries(txn_full, 12)
    fig = px.bar(
        tc.sort_values("Sales"),
        x="Sales",
        y="Country",
        color="Market",
        orientation="h",
        title="Top countries in the transaction data",
        color_discrete_sequence=PALETTE,
    )
    fig.update_layout(yaxis_title="")
    chart(fig, height=380)

# ===========================================================================
# TAB 3 — PRODUCTS & PRICING
# ===========================================================================
with tab_products:
    st.subheader("Which product categories perform well, and where does margin leak?")
    cat_full = A.category_table(txn_full)
    cshow = cat_full.copy()
    cshow["Profit Margin %"] = cshow["Profit Margin"] * 100
    cshow["CAGR %"] = cshow["CAGR"] * 100
    cshow["Avg Discount %"] = cshow["AvgDiscount"] * 100
    cshow["Sales Share %"] = cshow["Sales Share %"]
    cshow = cshow[
        ["Category", "Sales", "Sales Share %", "Profit", "Profit Margin %", "CAGR %", "Avg Discount %", "MedianUnitPrice", "Quantity"]
    ].rename(columns={"MedianUnitPrice": "Median unit price ($)"})
    st.dataframe(cshow.round(2), use_container_width=True, hide_index=True)

    sub = A.subcategory_table(df)
    c1, c2 = st.columns([1.15, 1])
    with c1:
        top_sub = sub.head(12).sort_values("Sales")
        fig = px.bar(
            top_sub,
            x="Sales",
            y="Sub-Category",
            orientation="h",
            color="Profit Margin",
            color_continuous_scale="RdYlGn",
            range_color=[-0.15, 0.25],
            hover_data={"Profit": ":,.0f", "Profit Margin": ":.1%", "Sales": ":,.0f"},
            title="Top 12 sub-categories by sales (colour = profit margin)",
        )
        fig.update_layout(yaxis_title="", coloraxis_colorbar_title="Margin")
        chart(fig, height=420)
    with c2:
        fig = px.scatter(
            sub,
            x="Sales",
            y="Profit Margin",
            size="Quantity",
            color="Category",
            hover_name="Sub-Category",
            hover_data={"Sales": ":,.0f", "Profit": ":,.0f", "Profit Margin": ":.1%"},
            title="Sub-category sales vs profit margin",
            color_discrete_sequence=PALETTE,
            size_max=48,
        )
        fig.update_xaxes(title="Sales ($)")
        fig.update_yaxes(tickformat=".0%", title="Profit margin")
        fig.add_hline(y=0, line_dash="dot", line_color=CORAL)
        chart(fig, height=420)

    neg = sub[sub["Profit"] < 0].sort_values("Profit")
    if len(neg):
        worst = neg.iloc[0]
        insight(
            f"<b>Margin leak:</b> <b>{worst['Sub-Category']}</b> generated {money(worst['Sales'])} of sales "
            f"but a <b>{money(worst['Profit'])}</b> loss (margin {pct(worst['Profit Margin'])}). "
            "Furniture as a whole earns only ~7% margin versus ~14% for Technology and Office Supplies — "
            "growth in the wrong category destroys profit."
        )

    st.markdown("### Discount discipline")
    bands = A.discount_bands(df)
    bshow = bands.copy()
    bshow["Profit Margin %"] = bshow["Profit Margin"] * 100
    bshow["Sales Share %"] = bshow["Sales Share %"]
    st.dataframe(
        bshow[["Discount Band", "Sales", "Sales Share %", "Profit", "Profit Margin %", "Orders", "OrderLines"]].round(2),
        use_container_width=True,
        hide_index=True,
    )
    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(
            bands,
            x="Discount Band",
            y="Sales",
            title="Sales by discount band",
            color_discrete_sequence=[TEAL],
        )
        chart(fig, height=330)
    with c2:
        colors = [CORAL if v < 0 else TEAL for v in bands["Profit"]]
        fig = go.Figure(go.Bar(x=bands["Discount Band"], y=bands["Profit"], marker_color=colors))
        fig.update_layout(title="Profit by discount band (red = loss)")
        chart(fig, height=330)

    loss_bands = bands[bands["Profit"] < 0]
    if len(loss_bands):
        loss_sales = loss_bands["Sales"].sum()
        loss_profit = loss_bands["Profit"].sum()
        share = loss_sales / txn_full["Sales"].sum() * 100
        insight(
            f"<b>Discount insight:</b> lines with discounts above 20% account for {share:.1f}% of sales "
            f"but lose <b>{money(abs(loss_profit))}</b> in aggregate. The 0% band earns a ~25% margin; "
            "discounting past 20% turns the transaction from profit engine into loss leader. "
            "Set a hard approval threshold around 20% and review the 12,544 loss-making order lines."
        )

    st.markdown("### Top products (selected filters)")
    tp = A.top_products(df, 12)
    st.dataframe(tp.round(2), use_container_width=True, hide_index=True)

# ===========================================================================
# TAB 4 — SHIPPING & WEIGHT
# ===========================================================================
with tab_shipping:
    st.subheader("How do shipping costs relate to parcel weight?")
    st.caption(
        "Cross-border parcel quotes: 330 real quotes across 11 destination countries and 5 weight tiers, "
        "snapshot 2026-12-02 (Zenodo #24944148, CC BY 4.0)."
    )
    countries = sorted(ship_full["country_name"].unique().tolist())
    sel_countries = st.multiselect(
        "Destination countries for the freight benchmark",
        countries,
        default=countries,
        key="shipping_countries",
    )
    ship = ship_full[ship_full["country_name"].isin(sel_countries)].copy()
    if ship.empty:
        st.warning("Select at least one destination country.")
    else:
        reg = A.weight_regression(ship)
        metric_strip(
            [
                ("Avg quote", f"¥{ship['Fee (CNY)'].mean():,.1f}", f"median ¥{ship['Fee (CNY)'].median():,.1f}"),
                ("Avg fee / kg", f"¥{ship['Fee per kg (CNY)'].mean():,.1f}", "varies with weight tier"),
                ("Avg delivery", f"{ship['Avg Days'].mean():.1f} days", "min–max midpoint"),
                ("Weight R²", f"{reg['r2']:.2f}", f"slope ¥{reg['slope']:.3f}/g"),
                ("Weight elasticity", f"{reg['log_elasticity']:.2f}", f"log-log R² {reg['log_r2']:.2f}"),
            ]
        )

        c1, c2 = st.columns([1.15, 1])
        with c1:
            fig = px.scatter(
                ship,
                x="Weight (g)",
                y="Fee (CNY)",
                color="country_name",
                hover_name="country_name",
                hover_data={"agent_name": True, "min_days": True, "max_days": True, "Fee (USD)": ":.2f"},
                opacity=0.55,
                title="Parcel fee vs weight (all quotes)",
                color_discrete_sequence=PALETTE,
            )
            xs = np.linspace(ship["Weight (g)"].min(), ship["Weight (g)"].max(), 100)
            fig.add_trace(
                go.Scatter(
                    x=xs,
                    y=reg["slope"] * xs + reg["intercept"],
                    mode="lines",
                    name="Linear fit",
                    line=dict(color=NAVY, width=2.5, dash="dash"),
                )
            )
            fig.update_layout(legend_title_text="Country")
            chart(fig, height=410)
        with c2:
            wt = A.shipping_weight_table(ship)
            fig = go.Figure()
            fig.add_trace(go.Bar(x=wt["Weight (g)"], y=wt["Avg Fee (CNY)"], name="Avg fee (CNY)", marker_color=TEAL))
            fig.add_trace(
                go.Scatter(
                    x=wt["Weight (g)"],
                    y=wt["Avg Fee per kg (CNY)"],
                    name="Avg fee per kg",
                    mode="lines+markers",
                    line=dict(color=GOLD, width=3),
                    yaxis="y2",
                )
            )
            fig.update_layout(
                title="Fee rises with weight, but per-kg cost falls",
                xaxis=dict(title="Weight (g)", tickvals=wt["Weight (g)"].tolist()),
                yaxis=dict(title="Avg fee (CNY)"),
                yaxis2=dict(title="Fee / kg (CNY)", overlaying="y", side="right", showgrid=False),
            )
            chart(fig, height=410)

        insight(
            f"<b>Weight insight:</b> freight increases almost linearly with weight "
            f"(¥{reg['slope']:.3f}/g, R² = {reg['r2']:.2f}); on a log-log view the elasticity is "
            f"{reg['log_elasticity']:.2f}. Per-kg cost falls from ¥247.99 at 250 g to ¥76.92 at 5,000 g "
            "(3.2× cheaper per kg), so consolidating orders and designing products/packages around the "
            "250 g–1 kg tiers is a direct margin lever. The 5 kg tier is expensive: average ¥384.6 and "
            "up to ¥604 for Saudi Arabia."
        )

        c1, c2 = st.columns(2)
        with c1:
            wt = A.shipping_weight_table(ship)
            fig = go.Figure()
            fig.add_trace(go.Bar(x=wt["Weight (g)"], y=wt["Avg Min Days"], name="Avg min days", marker_color=BLUE))
            fig.add_trace(go.Bar(x=wt["Weight (g)"], y=wt["Avg Max Days"], name="Avg max days", marker_color=GOLD))
            fig.update_layout(
                barmode="group",
                title="Delivery time window by weight tier",
                xaxis=dict(title="Weight (g)", tickvals=wt["Weight (g)"].tolist()),
                yaxis_title="Days",
            )
            chart(fig, height=350)
        with c2:
            ct = A.shipping_country_table(ship)
            st.markdown("**Destination country benchmark**")
            st.dataframe(
                ct[["Country", "Quotes", "Avg Fee (CNY)", "Avg Fee per kg (CNY)", "Avg Min Days", "Avg Max Days"]].round(1),
                use_container_width=True,
                hide_index=True,
                height=310,
            )

        fastest = ct.sort_values("Avg Min Days").iloc[0]
        cheapest = ct.sort_values("Avg Fee (CNY)").iloc[0]
        insight(
            f"<b>Country insight:</b> <b>{cheapest['Country']}</b> has the lowest average quote "
            f"(¥{cheapest['Avg Fee (CNY)']:.1f}) and <b>{fastest['Country']}</b> the fastest delivery window "
            f"(avg {fastest['Avg Min Days']:.1f}–{fastest['Avg Max Days']:.1f} days). "
            "Saudi Arabia is the most expensive destination (avg ¥206.1; up to ¥604 at 5 kg). "
            "Gateway choice matters as much as weight: route EU volume through UK/Germany benchmarks "
            "rather than treating all EU destinations as one logistics cost."
        )

        st.markdown("### Warehouse fulfillment benchmarks (QC arrival speed)")
        ft = A.fulfillment_table(ful_full)
        fshow = ft.copy()
        fshow["rate_20d"] = fshow["rate_20d"].round(1)
        fshow = fshow.rename(
            columns={
                "agent_name": "Agent",
                "rate_20d": "20-day QC arrival rate (%)",
                "median_days_p50": "P50 days",
                "p80_days": "P80 days",
                "samples": "Samples",
                "hits": "Hits",
            }
        )
        st.dataframe(
            fshow[["Agent", "20-day QC arrival rate (%)", "P50 days", "P80 days", "Samples", "Hits"]].round(1),
            use_container_width=True,
            hide_index=True,
        )
        st.caption(
            "Source: Zenodo #24944148 fulfillment-benchmarks.csv — rolling 20-day QC arrival rates and "
            "P50/P80 turnaround lead times (window 2026-09-28 to 2026-11-08)."
        )

        st.markdown("### Shipping cost inside the transaction data")
        ship_ratio = df.groupby("Ship Mode").agg(Sales=("Sales", "sum"), Ship=("Shipping Cost", "sum")).reset_index()
        ship_ratio["Shipping Ratio"] = ship_ratio["Ship"] / ship_ratio["Sales"]
        c1, c2 = st.columns(2)
        with c1:
            fig = px.bar(
                ship_ratio.sort_values("Shipping Ratio"),
                x="Shipping Ratio",
                y="Ship Mode",
                orientation="h",
                title="Shipping cost / sales by ship mode",
                color="Shipping Ratio",
                color_continuous_scale="Teal",
                text=ship_ratio.sort_values("Shipping Ratio")["Shipping Ratio"].map(lambda v: f"{v:.1%}"),
            )
            fig.update_layout(xaxis_tickformat=".0%", yaxis_title="", coloraxis_showscale=False)
            chart(fig, height=320)
        with c2:
            mkt_ratio = df.groupby("Market").agg(Sales=("Sales", "sum"), Ship=("Shipping Cost", "sum")).reset_index()
            mkt_ratio["Shipping Ratio"] = mkt_ratio["Ship"] / mkt_ratio["Sales"]
            fig = px.bar(
                mkt_ratio.sort_values("Shipping Ratio"),
                x="Shipping Ratio",
                y="Market",
                orientation="h",
                title="Shipping cost / sales by market",
                color="Shipping Ratio",
                color_continuous_scale="Teal",
                text=mkt_ratio.sort_values("Shipping Ratio")["Shipping Ratio"].map(lambda v: f"{v:.1%}"),
            )
            fig.update_layout(xaxis_tickformat=".0%", yaxis_title="", coloraxis_showscale=False)
            chart(fig, height=320)
        st.caption(
            "Superstore transaction data: freight is 10.7% of revenue overall; Standard Class is the cheapest "
            "mode (~8%), First/Same Day are ~17%."
        )

# ===========================================================================
# TAB 5 — SEASONALITY
# ===========================================================================
with tab_seasonal:
    st.subheader("Are there seasonal patterns?")
    st.caption("Monthly sales across the full 2011–2014 period.")
    my = A.monthly_by_year(txn_full)
    fig = px.line(
        my,
        x="Month",
        y="Sales",
        color="Year",
        markers=True,
        title="Monthly sales by year",
        color_discrete_sequence=PALETTE,
    )
    fig.update_xaxes(tickmode="array", tickvals=list(range(1, 13)), ticktext=MONTH_NAMES, title="Month")
    fig.update_yaxes(title="Sales ($)")
    chart(fig, height=390)

    c1, c2 = st.columns([1.2, 1])
    with c1:
        mt = A.monthly_totals(txn_full)
        fig = px.bar(
            mt,
            x="Month",
            y="Seasonal Index",
            color="Seasonal Index",
            color_continuous_scale="Teal",
            title="Seasonal index (1.0 = average month)",
            text=mt["Seasonal Index"].round(2),
        )
        fig.update_xaxes(tickmode="array", tickvals=list(range(1, 13)), ticktext=MONTH_NAMES, title="Month")
        fig.update_yaxes(title="Index")
        fig.add_hline(y=1.0, line_dash="dash", line_color=NAVY)
        fig.update_layout(coloraxis_showscale=False)
        chart(fig, height=380)
    with c2:
        qs = A.quarter_share(txn_full)
        fig = px.bar(qs, x="Quarter", y="Share %", title="Share of annual sales by quarter", color="Quarter",
                     color_discrete_sequence=PALETTE, text=qs["Share %"].round(1))
        fig.update_layout(showlegend=False, yaxis_title="Share of sales (%)")
        chart(fig, height=380)

    nov_dec = txn_full[txn_full["Month"].isin([11, 12])]["Sales"].sum() / txn_full["Sales"].sum() * 100
    feb_share = A.monthly_totals(txn_full).loc[1, "Sales Share %"]
    insight(
        f"<b>Seasonality insight:</b> Q4 contributes ~34% of annual sales and November–December alone "
        f"{nov_dec:.1f}%; February is the weakest month ({feb_share:.1f}%). June, August and September also "
        "show mid-year peaks. The practical move is to lock inventory and freight capacity before Q4, "
        "use the Feb/Jul troughs for campaigns or logistics maintenance, and align promotions with the "
        "Nov–Dec holiday rush."
    )

# ===========================================================================
# TAB 6 — DATA & QUALITY
# ===========================================================================
with tab_quality:
    st.subheader("Data collection, quality and preparation")
    qs = quality["superstore"]
    qsh = quality["shipping_benchmarks"]
    qf = quality["fulfillment_benchmarks"]

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            '<div class="src-card"><div class="src-name">Global Superstore</div>'
            '<div class="src-meta">51,290 rows · 24 columns · 2011–2014</div>'
            '<div class="src-desc">Global retail transactions with market, country, category, sales, profit, '
            'shipping cost and order dates. Public Kaggle dataset, mirrored on GitHub.</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            '<div class="src-card"><div class="src-name">Cross-border shipping benchmarks</div>'
            '<div class="src-meta">330 quotes · 11 countries · 5 weight tiers · snapshot 2026-12-02</div>'
            '<div class="src-desc">Real parcel freight quotes from 20 shopping agents across 11 destinations, '
            '250 g–5,000 g. Source: Zenodo #24944148, CC BY 4.0.</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            '<div class="src-card"><div class="src-name">Fulfillment benchmarks</div>'
            '<div class="src-meta">10 agents · QC window 2026-09-28 to 2026-11-08</div>'
            '<div class="src-desc">Rolling 20-day warehouse QC arrival rates and P50/P80 turnaround lead times. '
            'Source: Zenodo #24944148, CC BY 4.0.</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("### Quality assessment")
    metric_strip(
        [
            ("Raw → clean", f"{qs['raw_rows']:,} → {qs['clean_rows']:,}", f"{qs['rows_dropped_as_invalid']} invalid rows dropped"),
            ("Duplicates", f"{qs['duplicate_rows']}", f"duplicate Row IDs: {qs['duplicate_row_ids']}"),
            ("Missing postal code", f"{qs['missing_postal_code']:,}", f"{qs['missing_postal_code_pct']}% — imputed 'Unknown'"),
            ("Loss-making lines", f"{qs['negative_profit_rows']:,}", f"{qs['negative_profit_pct']}% of order lines"),
        ]
    )
    st.write("")

    quality_rows = [
        ("Orders", f"{qs['orders']:,}"),
        ("Products", f"{qs['products']:,}"),
        ("Countries", f"{qs['countries']}"),
        ("Order date range", f"{qs['min_order_date']} → {qs['max_order_date']}"),
        ("Invalid order/ship dates", f"{qs['invalid_order_dates']} / {qs['invalid_ship_dates']}"),
        ("Non-positive sales / quantity", f"{qs['negative_or_zero_sales']} / {qs['negative_or_zero_quantity']}"),
        ("Discount range", f"{qs['discount_min']:.0%} – {qs['discount_max']:.0%}"),
        ("Shipping quotes rows", f"{qsh['clean_rows']:,}"),
        ("Shipping countries / agents", f"{qsh['countries']} / {qsh['agents']}"),
        ("Weight tiers (g)", ", ".join(str(w) for w in qsh["weights_g"])),
        ("Quotes per country × weight", ", ".join(str(n) for n in qsh["quotes_per_country_weight"])),
        ("Fulfillment rows / agents", f"{qf['clean_rows']} / {qf['agents']}"),
        ("Shipping snapshot", qsh["snapshot_as_of"]),
    ]
    st.dataframe(pd.DataFrame(quality_rows, columns=["Metric", "Value"]), use_container_width=True, hide_index=True)

    st.markdown("### Cleaning and preparation steps")
    for step in quality["cleaning_steps"]:
        st.markdown(f"- {step}")

    st.markdown("### Data-quality notes and limitations")
    st.markdown(
        """
<div class="warn-box">
<b>Metadata vs CSV discrepancy:</b> The Zenodo record description mentions quotes from "33 shopping agents"
and weight tiers from 500 g to 5,000 g, but the shipped CSV contains <b>20 distinct agent_slug values</b> and a
<b>250 g tier</b>. I treat the CSV as the source of truth and report the actual values; this is exactly the kind
of discrepancy a data-quality check should surface.<br><br>
<b>Time and provenance mismatch:</b> Global Superstore covers 2011–2014; the shipping and fulfillment quotes are
a 2026-12-02 snapshot. They are linked as separate evidence (historical market/product behavior + current
logistics cost structure), never added together as if they were one company ledger.<br><br>
<b>Currency:</b> transaction monetary values are in the Global Superstore source currency (USD); freight quotes
are reported in CNY and USD as provided by the dataset. No concept of FX conversion is invented.<br><br>
<b>Not company-internal data:</b> Global Superstore is a public global retail dataset, not a Chinese cross-border
retailer's actual ledger. Recommendations are directional and should be validated against company data.
</div>
""",
        unsafe_allow_html=True,
    )

# ===========================================================================
# TAB 7 — RECOMMENDATIONS
# ===========================================================================
with tab_recs:
    st.subheader("Final challenge: which markets and products should a Chinese cross-border e-commerce company prioritise, and why?")
    st.caption("Recommendations are derived from the full historical transaction dataset and the 2026 shipping benchmarks.")

    ms = A.market_scores(txn_full)
    cs = A.category_scores(txn_full)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Market priority score**")
        mshow = ms[["Market", "Scale", "Growth", "Margin", "Logistics", "Priority Score", "CAGR", "Profit Margin", "Sales Share %"]].copy()
        mshow["Priority Score"] = mshow["Priority Score"].round(1)
        for col in ["Scale", "Growth", "Margin", "Logistics"]:
            mshow[col] = (mshow[col] * 100).round(1)
        for col in ["CAGR", "Profit Margin", "Sales Share %"]:
            mshow[col] = (mshow[col] * 100).round(1)
        st.dataframe(mshow.head(7).round(1), use_container_width=True, hide_index=True)
        st.caption("Weighting: Scale 35% · Growth 25% · Margin 25% · Shipping efficiency 15%. Scale is sales; growth is 2011–2014 CAGR; margin is profit/sales.")
    with c2:
        st.markdown("**Category priority score**")
        cshow = cs[["Category", "Scale", "Growth", "Margin", "Discount Discipline", "Priority Score", "CAGR", "Profit Margin", "Sales Share %"]].copy()
        for col in ["Scale", "Growth", "Margin", "Discount Discipline", "CAGR", "Profit Margin", "Sales Share %"]:
            cshow[col] = (cshow[col] * 100).round(1)
        st.dataframe(cshow.round(1), use_container_width=True, hide_index=True)
        st.caption("Weighting: Scale 30% · Growth 25% · Margin 30% · Discount discipline 15%.")

    st.markdown("### Recommendations")
    st.markdown(
        """
<div class="rec-card">
  <div class="rec-title">1. Prioritise EU and APAC as the core markets</div>
  <div class="rec-body">
    EU has the best balance of scale (23.2% of sales) and growth (CAGR 29.6%, margin 12.7%), while APAC is the
    largest market (28.4% of sales) with solid growth (23.7%) and margin (12.2%). Together they are ~51.6% of
    revenue. Canada is high-margin (26.6%) but only 0.5% of sales — run it as a small high-margin test, not a
    core growth bet. EMEA grows fast but earns only ~5.4% margin, so do not scale volume there without fixing
    discounts and cost-to-serve.
  </div>
</div>
<div class="rec-card">
  <div class="rec-title">2. Focus product strategy on Technology and Office Supplies</div>
  <div class="rec-body">
    Technology is the largest category (37.5% of sales) with the highest margin (~14.0%) and 25% CAGR;
    Office Supplies follows with 30.0% of sales, ~13.7% margin and 24.6% CAGR. Strong sub-categories include
    Copiers, Phones, Accessories, Paper and Binders (margins 13–24%). Furniture earns only 6.9% margin and
    Tables alone loses ~$64k on $757k of sales (-8.5% margin) — avoid deep discounting there and treat it as
    a bundle/attach item rather than a profit driver.
  </div>
</div>
<div class="rec-card">
  <div class="rec-title">3. Engineer the parcel around weight: aim for 250 g–1 kg and consolidate orders</div>
  <div class="rec-body">
    Freight rises strongly with weight (linear slope ¥0.068/g, R²=0.905; log elasticity 0.62), but the per-kg
    price falls from ¥248 at 250 g to ¥77 at 5,000 g (3.2× cheaper per kg). So ship lightweight, high-value
    items (Technology accessories, Phone accessories, Paper/Office supplies) in the 250 g–1 kg range; bundle
    small orders into one parcel or set a free-shipping threshold to push into the 1–2 kg tier. Avoid heavy
    Furniture parcels, especially 5 kg to Saudi Arabia (quotes reached ¥537–604).
  </div>
</div>
<div class="rec-card">
  <div class="rec-title">4. Use UK / Germany as the EU logistics gateway and watch the destination cost curve</div>
  <div class="rec-body">
    In the benchmark, the UK has the lowest average quote (¥134.8) and Germany the fastest delivery window
    (avg 11.6–18.6 days), while Saudi Arabia is the most expensive destination (avg ¥206.1). For EU demand,
    compare landed cost via UK/Germany rather than assuming one EU freight rate. The lowest quote observed is
    ¥40 for 250–500 g to the UK.
  </div>
</div>
<div class="rec-card">
  <div class="rec-title">5. Fix the discount and seasonality playbook</div>
  <div class="rec-body">
    Lines with discounts above 20% account for 15.3% of sales but lose ~$814.7k in aggregate; the 0% band
    still earns ~25% margin. Cap routine discounts near 20% with approval above it, and review the 12,544
    loss-making order lines. Q4 drives ~34% of annual sales (Nov–Dec ~24.8%); reserve inventory and freight
    capacity before October and use February/July troughs for campaigns and process improvements.
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown(
        """
<div class="insight">
<b>One-line answer:</b> Prioritise <b>EU + APAC</b>, lead with <b>Technology and Office Supplies</b>
(especially Copiers, Phones, Accessories, Paper, Binders), ship <b>lightweight 250 g–1 kg parcels</b>
through <b>UK/Germany</b> gateways, cap discounts at ~20%, and avoid scaling low-margin Furniture/Hospitality
categories and heavy 5 kg parcels.
</div>
""",
        unsafe_allow_html=True,
    )
