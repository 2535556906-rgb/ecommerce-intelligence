"""Smoke tests for the data pipeline and analysis helpers."""

from src import analysis as A
from src.data import get_data


def test_data_quality_and_shapes():
    txn, ship, ful, quality = get_data()
    assert len(txn) == 51290
    assert txn["Order ID"].nunique() == 25035
    assert txn["Market"].nunique() == 7
    assert txn["Category"].nunique() == 3
    assert len(ship) == 330
    assert ship["country"].nunique() == 11
    assert sorted(ship["Weight (g)"].unique()) == [250, 500, 1000, 2000, 5000]
    assert len(ful) == 10
    assert quality["superstore"]["duplicate_rows"] == 0
    assert quality["superstore"]["invalid_order_dates"] == 0


def test_market_and_category_priority():
    txn, ship, ful, quality = get_data()
    ms = A.market_scores(txn)
    assert ms.iloc[0]["Market"] == "EU"
    assert ms["Priority Score"].between(0, 100).all()
    cs = A.category_scores(txn)
    assert list(cs["Category"].head(2)) == ["Technology", "Office Supplies"]


def test_shipping_weight_relationship():
    txn, ship, ful, quality = get_data()
    reg = A.weight_regression(ship)
    assert reg["r2"] > 0.85
    assert reg["slope"] > 0
    assert reg["log_elasticity"] > 0.5
    wt = A.shipping_weight_table(ship)
    assert wt["Avg Fee (CNY)"].is_monotonic_increasing
    assert wt["Avg Fee per kg (CNY)"].is_monotonic_decreasing
