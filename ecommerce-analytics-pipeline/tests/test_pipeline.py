import pandas as pd
import pytest

from src.pipeline import transform


def sample_data():
    return {
        "customers": pd.DataFrame([
            {"customer_id": 1, "customer_name": "Asha", "city": "Pune"},
        ]),
        "products": pd.DataFrame([
            {"product_id": 10, "product_name": "Keyboard", "category": "Electronics", "unit_price": 500.0},
        ]),
        "orders": pd.DataFrame([
            {"order_id": 100, "customer_id": 1, "product_id": 10, "order_date": "2025-01-02", "quantity": 2},
        ]),
    }


def test_transform_calculates_revenue_and_month():
    result = transform(sample_data())
    assert len(result) == 1
    assert result.loc[0, "revenue"] == 1000.0
    assert result.loc[0, "sales_month"] == "2025-01"
    assert result.loc[0, "customer_name"] == "Asha"


def test_transform_keeps_product_category():
    result = transform(sample_data())
    assert result.loc[0, "category"] == "Electronics"
