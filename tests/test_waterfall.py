"""Pytest suite for saas-mrr-waterfall-lite."""

from mrr_lite import compute_waterfall_from_rows


def test_annual_amortization_and_waterfall_movements() -> None:
    rows = [
        {"customer_id": "A", "start_month": "2026-01", "billing_interval": "annual", "amount_usd": "1200.00"},
        {"customer_id": "B", "start_month": "2026-01", "billing_interval": "monthly", "amount_usd": "100.00"},
        {"customer_id": "B", "start_month": "2026-02", "billing_interval": "monthly", "amount_usd": "180.00"},
        {"customer_id": "B", "start_month": "2026-03", "billing_interval": "monthly", "amount_usd": "120.00"},
        {"customer_id": "B", "start_month": "2026-05", "billing_interval": "monthly", "amount_usd": "120.00"},
    ]
    by_m = {r["month"]: r for r in compute_waterfall_from_rows(rows)}
    assert by_m["2026-01"]["new_mrr"] == "200.00"
    assert by_m["2026-02"]["expansion_mrr"] == "80.00"
    assert by_m["2026-03"]["contraction_mrr"] == "60.00"
    assert by_m["2026-04"]["churned_mrr"] == "120.00"
    assert by_m["2026-05"]["reactivation_mrr"] == "120.00"
