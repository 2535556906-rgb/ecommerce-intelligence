"""Build the processed datasets and print the data-quality summary.

Usage (from project root):
    python pipeline.py
"""

from src.data import build_processed


def main() -> None:
    quality = build_processed(force=True)
    s = quality["superstore"]
    sh = quality["shipping_benchmarks"]
    f = quality["fulfillment_benchmarks"]
    print("=== Data preparation complete ===")
    print(
        f"Transactions: {s['raw_rows']:,} raw -> {s['clean_rows']:,} clean rows | "
        f"{s['orders']:,} orders | {s['products']:,} products | {s['countries']} countries"
    )
    print(
        f"Quality: duplicates={s['duplicate_rows']}, invalid dates={s['invalid_order_dates']}, "
        f"negative sales={s['negative_or_zero_sales']}, "
        f"missing postal code={s['missing_postal_code']:,} ({s['missing_postal_code_pct']}%), "
        f"loss-making rows={s['negative_profit_rows']:,} ({s['negative_profit_pct']}%)"
    )
    print(
        f"Shipping quotes: {sh['clean_rows']} rows | {sh['countries']} countries | "
        f"{sh['agents']} agents | weights={sh['weights_g']} | snapshot={sh['snapshot_as_of']}"
    )
    print(
        f"Fulfillment: {f['clean_rows']} rows | {f['agents']} agents | "
        f"{f['window_from']} to {f['window_through']}"
    )


if __name__ == "__main__":
    main()
