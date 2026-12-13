
import pandas as pd

from charts import (
    monthly_revenue,
    outlet_revenue,
    category_mix,
    bill_stats,
    temp_vs_cold_coffee,
)
from dashboard import panel_data, write_dashboard
from story import monthly_mix


def sample_sales():
    return pd.DataFrame({
        "date": pd.to_datetime([
            "2025-01-01",
            "2025-01-02",
            "2025-02-01",
            "2025-02-02",
            "2025-01-03",
        ]),
        "outlet": [
            "Anna Nagar",
            "Anna Nagar",
            "T Nagar",
            "T Nagar",
            "Anna Nagar",
        ],
        "city": [
            "Chennai",
            "Chennai",
            "Chennai",
            "Chennai",
            "Chennai",
        ],
        "category": [
            "Filter Coffee",
            "Cold Coffee",
            "Filter Coffee",
            "Cold Coffee",
            "Sweets",
        ],
        "revenue": [1000, 500, 2000, 1000, 300],
        "items": [100, 50, 200, 100, 30],
    })


def sample_bills():
    return pd.DataFrame({
        "date": pd.to_datetime([
            "2025-01-01",
            "2025-01-02",
            "2025-02-01",
        ]),
        "outlet": [
            "Anna Nagar",
            "Anna Nagar",
            "T Nagar",
        ],
        "amount": [150, 1200, 300],
        "hour": [9, 10, 11],
    })


def sample_weather():
    return pd.DataFrame({
        "date": pd.to_datetime([
            "2025-01-02",
            "2025-02-02",
        ]),
        "city": ["Chennai", "Chennai"],
        "max_temp_c": [30, 32],
    })


def test_monthly_revenue():
    result = monthly_revenue(sample_sales())
    assert result["2025-01"] == 1800
    assert result["2025-02"] == 3000


def test_outlet_revenue_sorted_descending():
    result = outlet_revenue(sample_sales())
    assert result.index[0] == "T Nagar"
    assert result.iloc[0] == 3000


def test_category_mix_percentages():
    result = category_mix(sample_sales())
    assert abs(result.loc["Anna Nagar"].sum() - 100.0) < 0.2
    assert "Filter Coffee" in result.columns


def test_bill_stats():
    result = bill_stats(sample_bills())
    assert result["bills"] == 3
    assert result["median"] == 300
    assert result["pct_over_1000"] == 33.3


def test_temperature_cold_coffee_merge():
    result, correlation = temp_vs_cold_coffee(
        sample_sales(),
        sample_weather(),
    )
    assert len(result) == 2
    assert "max_temp_c" in result.columns
    assert "cold_coffee_items" in result.columns
    assert correlation == 1.0


def test_dashboard_panel_data():
    monthly, categories, heat = panel_data(
        sample_sales(),
        sample_bills(),
    )
    assert monthly["2025-01"] == 1800
    assert monthly["2025-02"] == 3000
    assert categories.sum() == 4800
    assert heat.shape == (7, 17)


def test_dashboard_outlet_filter():
    monthly, categories, heat = panel_data(
        sample_sales(),
        sample_bills(),
        outlet="Anna Nagar",
    )
    assert monthly.sum() == 1800
    assert categories.sum() == 1800
    assert heat.values.sum() == 2


def test_write_dashboard_creates_html(tmp_path):
    import plotly.graph_objects as go

    output_file = tmp_path / "dashboard.html"
    result = write_dashboard(go.Figure(), str(output_file))

    assert output_file.exists()
    assert result == str(output_file)
    assert output_file.stat().st_size > 0


def test_monthly_mix():
    result = monthly_mix(sample_sales())

    assert len(result) == 2
    assert "Cold Coffee" in result.columns
    assert abs(result.loc["2025-01"].sum() - 100.0) < 0.2
    assert abs(result.loc["2025-02"].sum() - 100.0) < 0.2
