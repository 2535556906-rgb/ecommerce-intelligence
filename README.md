# Cross-Border E-commerce Intelligence Platform

A working data-engineering prototype for a Chinese cross-border e-commerce company selling small parcels worldwide. It covers the complete workflow from **data collection → data quality & preparation → analysis → Streamlit dashboard → business recommendations**.

**Business question:** Which overseas markets and product categories should the company prioritise, and why?

---

## Data sources (real, public)

| Dataset | Source | Size / scope | License / note |
|---|---|---|---|
| Global Superstore transactions | Public Kaggle "Global Superstore" dataset, mirrored on GitHub ([bidhan666/global_superstore](https://github.com/bidhan666/global_superstore)) | 51,290 order lines, 25,035 orders, 10,292 products, 147 countries, 2011–2014 | Public dataset; monetary values in its source currency (USD) |
| Cross-border shipping benchmarks | [Zenodo record 24944148](https://zenodo.org/records/24944148) | 330 parcel freight quotes, 11 destination countries, 5 weight tiers (250 g–5,000 g), snapshot 2026-12-02 | CC BY 4.0 |
| Warehouse fulfillment benchmarks | [Zenodo record 24944148](https://zenodo.org/records/24944148) | 10 agents, rolling 20-day QC arrival rates and P50/P80 turnaround, 2026-09-28 → 2026-11-08 | CC BY 4.0 |

Collection is reproducible with `python download_data.py` (web download of public files, no scraping of personal data, no API keys required).

> The project intentionally combines two different evidence layers: historical transaction behaviour (2011–2014) and current cross-border parcel cost structure (2026 snapshot). They are never summed as one ledger.

---

## Dashboard preview

![Dashboard overview](assets/dashboard_overview.png)

The interface follows an Apple HIG-inspired design pass: system font stack (SF Pro / Helvetica Neue / Segoe UI), a restrained palette of `#F5F5F7` background, `#1D1D1F` ink and a single `#0071E3` accent, hairline dividers, one continuous metrics surface, no decorative gradients or emoji icons. The pass was informed by these open-source skills:

- [chaos-xxl/apple-design-skill](https://github.com/chaos-xxl/apple-design-skill) — Apple design tokens, typography and layout guidance
- [seira-14/unslop](https://github.com/seira-14/unslop) — anti-AI-slop UI craft playbook
- [anthropics/skills/frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) — distinctive, intentional frontend design

---

## Run locally

```bash
pip install -r requirements.txt
python download_data.py        # optional: raw files are already included in data/raw
python pipeline.py             # clean + feature engineer + data-quality report
streamlit run app.py
```

Open the local URL printed by Streamlit (normally http://localhost:8501).

Project layout:

```
ecommerce-intelligence/
├── app.py                    # Streamlit dashboard (7 tabs)
├── pipeline.py               # builds processed data + prints quality summary
├── download_data.py          # downloads the 3 public raw files
├── src/
│   ├── data.py               # loading, cleaning, feature engineering
│   └── analysis.py           # KPIs, market/category analytics, scoring, shipping stats
├── data/
│   ├── raw/                  # superstore.csv + shipping/fulfillment benchmarks
│   └── processed/            # cleaned CSVs + data_quality.json
├── .streamlit/config.toml    # theme
└── requirements.txt
```

---

## Data quality and preparation

| Check | Result |
|---|---|
| Raw → clean transaction rows | 51,290 → 51,290 (0 invalid dropped) |
| Duplicate rows / duplicate Row IDs | 0 / 0 |
| Invalid Order / Ship dates | 0 / 0 |
| Missing Postal Code | 41,296 (80.51%) → imputed `Unknown`; not used in analysis |
| Non-positive Sales / Quantity | 0 / 0 |
| Discount range | 0% – 85% |
| Loss-making order lines | 12,544 (24.46%) |
| Shipping quotes | 330 rows, 11 countries, 20 agents, 5 weight tiers, 6 quotes per country × weight |
| Fulfillment benchmarks | 10 agents, window 2026-09-28 → 2026-11-08 |

Cleaning steps (implemented in `src/data.py`):

- read `superstore.csv` with `latin-1` (file contains accented characters);
- coerce numeric columns and parse mixed `d-m-Y` / `m/d/Y` dates (`dayfirst=True`, 0 unparsed);
- drop exact duplicates and rows missing core fields (none);
- impute missing Postal Code to `Unknown` (column unused in analysis, documented);
- engineer `Year`, `Month`, `Quarter`, `Unit Price` (Sales / Quantity), `Shipping Ratio` (Shipping Cost / Sales), `Profit Margin`;
- clean shipping quotes: numeric weights/fees/days, `Fee per kg`, average delivery days;
- clean fulfillment dates and numeric metrics;
- write a machine-readable `data_quality.json` report.

**Surfaced metadata discrepancy:** the Zenodo description mentions "33 shopping agents" and weight tiers from 500 g–5,000 g, while the CSV contains **20 distinct `agent_slug` values** and a **250 g tier**. The CSV is treated as source of truth and the actual values are reported.

**Limitations:**

- Global Superstore is a public global retail dataset, not a Chinese cross-border retailer's internal ledger. Results are directional and should be validated on company data.
- Historical transactions (2011–2014) and 2026 shipping quotes are different periods; the dashboard keeps them separate.
- Postal code is 80.5% missing, blocking city-level analysis.
- 24.46% of order lines lose money, and discounts reach 85% — margin discipline is a real business risk in the data.

---

## Key findings & business answers

### 1. Which overseas markets offer the best opportunity?

| Market | Sales share | CAGR 2011–2014 | Profit margin |
|---|---:|---:|---:|
| APAC | 28.4% | 23.7% | 12.2% |
| EU | 23.2% | 29.6% | 12.7% |
| US | 18.2% | 14.9% | 12.5% |
| LATAM | 17.1% | 22.4% | 10.2% |
| EMEA | 6.4% | 30.3% | 5.4% |
| Africa | 6.2% | 30.6% | 11.3% |
| Canada | 0.5% | 39.6% | 26.6% |

Priority ranking (weighted score: scale 35% · growth 25% · margin 25% · shipping efficiency 15%) puts **EU #1 (64.3)**, **APAC #2 (59.5)**, **Canada #3 (53.7)** — but Canada is only 0.5% of sales, so it is a niche high-margin test rather than a core market. **EMEA grows fast but has only ~5.4% margin**: do not scale volume without fixing cost/discounts.

### 2. Which product categories perform well?

| Category | Sales share | CAGR | Profit margin |
|---|---:|---:|---:|
| Technology | 37.5% | 25.0% | 14.0% |
| Office Supplies | 30.0% | 24.6% | 13.7% |
| Furniture | 32.5% | 22.1% | 6.9% |

Category priority: **Technology (100)** ≫ **Office Supplies (87.9)** ≫ **Furniture (26.0)**. Furniture's **Tables** sub-category is the only loss-making sub-category: **-$64k profit on $757k sales (margin -8.5%)**. Strong sub-categories: Copiers, Phones, Accessories, Paper, Binders (margins ~13–24%).

### 3. How do product prices vary across markets?

Median unit price differs sharply by market and category: e.g. Technology median unit price is ~$53.6 in the US vs ~$121.5 in the EU, ~$118.8 in APAC; Office Supplies ~$7.4 (US) vs ~$23.5 (EU). One global price leaves money on the table; price localisation and discount policy should be market-specific.

### 4. How do shipping costs relate to parcel weight?

From the 330 cross-border parcel quotes:

- average fee: **¥62 (250 g) → ¥77 (500 g) → ¥117 (1 kg) → ¥192 (2 kg) → ¥385 (5 kg)**;
- linear fit: **¥0.068/g**, **R² = 0.905**; log-log elasticity **0.62**;
- **per-kg cost falls from ¥248 (250 g) to ¥77 (5 kg)** — 3.2× cheaper per kg at the top tier;
- delivery window: ~11–12 days average at 250 g–1 kg, ~19 min / 31 max days at 2 kg, ~34 min / 50 max days at 5 kg;
- destination: **UK cheapest average (¥134.8)**, **Germany fastest (avg 11.6–18.6 days)**, **Saudi Arabia most expensive (avg ¥206.1; up to ¥604 at 5 kg)**; Canada is cheap-ish (¥139.4) but slow (avg 29.8–54.1 days).

Transaction data also shows freight is **10.7% of revenue** overall: **Standard Class ~8.1%**, Second Class ~12.2%, First Class ~16.8%, Same Day ~17.4%. Shipping mode is a clear cost lever.

### 5. Are there seasonal patterns?

**Yes, Q4 is the peak:** Q4 = **34.0%** of annual sales, November–December alone = **24.8%**; November and December have the highest monthly shares (~12.3% and ~12.5%). February is the weakest month (~4.3%), with mid-year peaks in June (~10.0%), August (~10.2%) and September (~11.4%). Plan inventory and freight capacity before Q4; use Feb/Jul troughs for campaigns and process work.

### Margin leak: discounts above 20%

Discount bands (aggregate, full dataset):

| Discount band | Sales share | Profit |
|---|---:|---:|
| 0% | 55.3% | +$1.77M (margin ~25%) |
| 0–10% | 15.5% | +$338k |
| 10–20% | 13.9% | +$173k |
| 20–50% | 12.3% | **-$402k** |
| 50%+ | 2.9% | **-$413k** |

Discounts above 20% account for **15.3% of sales but lose ~$814.7k in aggregate**. Cap routine discounts near 20%, require approval above it, and review the 12,544 loss-making order lines.

---

## Final challenge — one-line answer

**Prioritise EU + APAC; lead with Technology and Office Supplies (Copiers, Phones, Accessories, Paper, Binders); engineer 250 g–1 kg high-value parcels and consolidate orders; use UK/Germany logistics gateways for the EU; cap discounts at ~20%; avoid scaling low-margin Furniture/Tables and heavy 5 kg parcels.**

## Dashboard tabs

1. **Overview** — KPI cards, market mix, category mix, yearly trend, top countries.
2. **Markets** — market table with CAGR/margin/share, growth-vs-margin bubble chart, median unit price heatmap.
3. **Products & Pricing** — category and sub-category performance, discount-band profit/loss analysis, top products.
4. **Shipping & Weight** — fee-vs-weight scatter + regression, per-kg cost curve, delivery days, destination table, fulfillment benchmarks, shipping-ratio by ship mode/market.
5. **Seasonality** — monthly sales by year, seasonal index, quarterly share.
6. **Data & Quality** — sources, quality metrics, cleaning steps, limitations.
7. **Recommendations** — priority scores, recommendation cards and final answer.
