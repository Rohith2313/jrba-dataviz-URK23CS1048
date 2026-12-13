
import os
import sys

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from viz_utils import CATEGORIES, PALETTE, GREY, CATEGORY_COLOURS


SOURCE = "Source: Thenkoodu Kaapi sales data, 2025"


# AI-assisted (ChatGPT), checked by me.
# Load the three original datasets without modifying their contents.

def load_sales(path="data/daily_sales.csv"):
    return pd.read_csv(path, parse_dates=["date"])


def load_bills(path="data/bills.csv"):
    return pd.read_csv(path, parse_dates=["date"])


def load_weather(path="data/weather.csv"):
    return pd.read_csv(path, parse_dates=["date"])


def monthly_revenue(sales):
    result = (
        sales.assign(month=sales["date"].dt.strftime("%Y-%m"))
        .groupby("month")["revenue"]
        .sum()
        .astype(int)
    )
    return result.sort_index()


def outlet_revenue(sales):
    return (
        sales.groupby("outlet")["revenue"]
        .sum()
        .astype(int)
        .sort_values(ascending=False)
    )


def category_mix(sales):
    totals = (
        sales.pivot_table(
            index="outlet",
            columns="category",
            values="revenue",
            aggfunc="sum",
            fill_value=0
        )
    )

    totals = totals.reindex(columns=CATEGORIES, fill_value=0)

    order = outlet_revenue(sales).index
    totals = totals.reindex(order)

    percentages = totals.div(totals.sum(axis=1), axis=0) * 100

    return percentages.round(1)


def bill_stats(bills):
    amounts = bills["amount"]

    return {
        "bills": int(amounts.count()),
        "median": int(amounts.median()),
        "q1": int(amounts.quantile(0.25)),
        "q3": int(amounts.quantile(0.75)),
        "mean": round(float(amounts.mean()), 2),
        "pct_over_1000": round(
            float((amounts > 1000).mean() * 100), 1
        )
    }


def temp_vs_cold_coffee(sales, weather):
    cold = sales.loc[
        sales["category"] == "Cold Coffee",
        ["date", "outlet", "city", "items"]
    ].rename(columns={"items": "cold_coffee_items"})

    result = cold.merge(
        weather[["date", "city", "max_temp_c"]],
        on=["date", "city"],
        how="inner",
        validate="many_to_one"
    )

    result = result[
        ["date", "outlet", "city", "max_temp_c", "cold_coffee_items"]
    ]

    correlation = round(
        float(result["max_temp_c"].corr(result["cold_coffee_items"])),
        2
    )

    return result, correlation


def _colour_from_palette(index):
    if isinstance(PALETTE, dict):
        values = list(PALETTE.values())
    else:
        values = list(PALETTE)

    return values[index % len(values)]


def _category_colour(category, index):
    if isinstance(CATEGORY_COLOURS, dict):
        return CATEGORY_COLOURS[category]

    return CATEGORY_COLOURS[index % len(CATEGORY_COLOURS)]


def _finish_chart(fig):
    fig.text(0.01, 0.01, SOURCE, fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    return fig


def chart_q1(monthly):
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.plot(
        monthly.index,
        monthly.values,
        marker="o",
        linewidth=2,
        color=_colour_from_palette(0)
    )

    ax.set_title("Monthly Revenue Across All Thenkoodu Kaapi Outlets")
    ax.set_xlabel("Month (2025)")
    ax.set_ylabel("Revenue (₹)")
    ax.tick_params(axis="x", rotation=45)

    return _finish_chart(fig)


def chart_q2(outlets):
    fig, ax = plt.subplots(figsize=(8, 5))

    ordered = outlets.sort_values(ascending=True)

    ax.barh(
        ordered.index,
        ordered.values,
        color=_colour_from_palette(0)
    )

    ax.set_title("Total Revenue by Outlet in 2025")
    ax.set_xlabel("Revenue (₹)")
    ax.set_ylabel("Outlet")
    ax.set_xlim(left=0)

    return _finish_chart(fig)


def chart_q3(mix):
    fig, ax = plt.subplots(figsize=(10, 5))

    left = np.zeros(len(mix))

    for i, category in enumerate(CATEGORIES):
        values = mix[category].to_numpy()

        ax.bar(
            mix.index,
            values,
            bottom=left,
            label=category,
            color=_category_colour(category, i)
        )

        left += values

    ax.set_title("Percentage Share of Revenue by Category and Outlet")
    ax.set_xlabel("Outlet")
    ax.set_ylabel("Share of Revenue (%)")
    ax.set_ylim(0, 100)
    ax.legend(title="Category", bbox_to_anchor=(1.02, 1), loc="upper left")

    return _finish_chart(fig)


def chart_q4(bills, stats):
    fig, ax = plt.subplots(figsize=(8, 5))

    amounts = bills["amount"]

    ax.hist(
        amounts[amounts <= 1000],
        bins=np.arange(0, 1050, 50),
        color=_colour_from_palette(0),
        edgecolor=GREY
    )

    ax.axvline(
        stats["median"],
        color=_colour_from_palette(1),
        linestyle="--",
        linewidth=2,
        label=f'Median: ₹{stats["median"]}'
    )

    ax.axvline(
        stats["mean"],
        color=_colour_from_palette(2),
        linestyle="-.",
        linewidth=2,
        label=f'Mean: ₹{stats["mean"]:.2f}'
    )

    ax.set_title("Distribution of Customer Bill Amounts up to ₹1,000")
    ax.set_xlabel("Bill Amount (₹)")
    ax.set_ylabel("Number of Bills")
    ax.set_xlim(0, 1000)
    ax.set_xticks(np.arange(0, 1001, 100))
    ax.legend()

    return _finish_chart(fig)


def chart_q5(df, r):
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.scatter(
        df["max_temp_c"],
        df["cold_coffee_items"],
        color=_colour_from_palette(0),
        alpha=0.65
    )

    ax.set_title(
        f"Relationship Between Daily Temperature and Cold Coffee Sales (r = {r:.2f})"
    )
    ax.set_xlabel("Maximum Temperature (°C)")
    ax.set_ylabel("Cold Coffee Items Sold (cups)")

    return _finish_chart(fig)


def main(argv=None):
    os.makedirs("out", exist_ok=True)

    sales = load_sales()
    bills = load_bills()
    weather = load_weather()

    monthly = monthly_revenue(sales)
    outlets = outlet_revenue(sales)
    mix = category_mix(sales)
    stats = bill_stats(bills)
    temperature_data, correlation = temp_vs_cold_coffee(sales, weather)

    rows = len(sales)
    outlet_count = sales["outlet"].nunique()
    day_count = sales["date"].nunique()

    best_month = monthly.idxmax()
    lowest_month = monthly.idxmin()
    top_outlet = outlets.index[0]

    print(f"Rows: {rows} (outlets {outlet_count}, days {day_count})")
    print(f"Total revenue: Rs {int(sales['revenue'].sum())}")
    print(
        f"Best month: {best_month} (Rs {monthly[best_month]}), "
        f"lowest: {lowest_month} (Rs {monthly[lowest_month]})"
    )
    print(f"Top outlet: {top_outlet} (Rs {outlets[top_outlet]})")
    print(
        f"Bills: median Rs {stats['median']}, "
        f"average Rs {stats['mean']:.2f}, "
        f"over Rs 1000: {stats['pct_over_1000']:.1f}%"
    )
    print(f"Temperature vs cold coffee: r = {correlation:.2f}")

    charts = [
        chart_q1(monthly),
        chart_q2(outlets),
        chart_q3(mix),
        chart_q4(bills, stats),
        chart_q5(temperature_data, correlation)
    ]

    for i, fig in enumerate(charts, start=1):
        fig.savefig(f"out/q{i}.png", dpi=150)
        plt.close(fig)

    return 0


if __name__ == "__main__":
    sys.exit(main())
