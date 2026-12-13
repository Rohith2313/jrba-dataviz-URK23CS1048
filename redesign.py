
import os
import sys
import math

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from viz_utils import PALETTE, GREY, CATEGORIES, CATEGORY_COLOURS
from charts import load_sales, SOURCE


# Machado et al. (2009), deuteranopia simulation matrix.
DEUTAN = [
    [0.367322, 0.860646, -0.227968],
    [0.280085, 0.672501, 0.047413],
    [-0.011820, 0.042940, 0.968881]
]


# AI-assisted (ChatGPT), checked by me.
# Aggregate revenue per outlet-day before calculating weekday/weekend averages.

def weekday_weekend(sales):
    daily = (
        sales.groupby(["date", "outlet"], as_index=False)["revenue"]
        .sum()
    )

    daily["day_type"] = daily["date"].dt.day_of_week.map(
        lambda day: "Weekend" if day >= 5 else "Weekday"
    )

    averages = daily.groupby("day_type")["revenue"].mean()

    return {
        "Weekday": int(round(averages["Weekday"])),
        "Weekend": int(round(averages["Weekend"]))
    }


def lie_factor(v1, v2, axis_min=0):
    if v1 == 0 or v1 == axis_min:
        raise ValueError("v1 and the axis baseline must be non-zero and different")

    data_change = (v2 - v1) / v1
    shown_change = (
        ((v2 - axis_min) - (v1 - axis_min)) / (v1 - axis_min)
    )

    if data_change == 0:
        raise ValueError("Data change must not be zero")

    return round(shown_change / data_change, 2)


def monthly_items(sales):
    data = sales.copy()
    data["month"] = data["date"].dt.strftime("%Y-%m")

    selected = data[
        data["category"].isin(["Filter Coffee", "Cold Coffee"])
    ]

    result = selected.pivot_table(
        index="month",
        columns="category",
        values="items",
        aggfunc="sum",
        fill_value=0
    )

    result = result.reindex(
        columns=["Filter Coffee", "Cold Coffee"],
        fill_value=0
    )

    return result.astype(int).sort_index()


def city_share(sales):
    revenue = sales.groupby("city")["revenue"].sum()
    percentages = revenue / revenue.sum() * 100

    return percentages.round(1).sort_values(ascending=False)


def _rgb(colour):
    value = colour.lstrip("#")

    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)

    if len(value) != 6:
        raise ValueError("Colour must be a 3-digit or 6-digit hex value")

    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def _linear_channel(value):
    channel = value / 255

    if channel <= 0.04045:
        return channel / 12.92

    return ((channel + 0.055) / 1.055) ** 2.4


def relative_luminance(colour):
    r, g, b = _rgb(colour)

    R, G, B = (
        _linear_channel(r),
        _linear_channel(g),
        _linear_channel(b)
    )

    luminance = 0.2126 * R + 0.7152 * G + 0.0722 * B

    return round(luminance, 4)


def contrast_ratio(c1, c2):
    L1 = relative_luminance(c1)
    L2 = relative_luminance(c2)

    lighter = max(L1, L2)
    darker = min(L1, L2)

    return round((lighter + 0.05) / (darker + 0.05), 2)


def simulate_deuteranopia(colour):
    rgb = _rgb(colour)

    linear = [
        _linear_channel(value)
        for value in rgb
    ]

    transformed = [
        sum(DEUTAN[row][col] * linear[col] for col in range(3))
        for row in range(3)
    ]

    transformed = [
        min(1.0, max(0.0, value))
        for value in transformed
    ]

    def to_srgb(value):
        if value <= 0.0031308:
            return 12.92 * value

        return 1.055 * (value ** (1 / 2.4)) - 0.055

    result = [
        round(to_srgb(value) * 255)
        for value in transformed
    ]

    return "#" + "".join(f"{value:02X}" for value in result)


def colour_distance(c1, c2):
    rgb1 = _rgb(c1)
    rgb2 = _rgb(c2)

    return round(math.dist(rgb1, rgb2), 1)


def _finish_chart(fig):
    fig.text(0.01, 0.01, SOURCE, fontsize=8)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    return fig


def fix_chart1(ww):
    fig, ax = plt.subplots(figsize=(8, 5))

    labels = ["Weekday", "Weekend"]
    values = [ww["Weekday"], ww["Weekend"]]

    colours = [PALETTE["blue"], PALETTE["orange"]]

    bars = ax.bar(
        labels,
        values,
        color=colours
    )

    difference = (
        (ww["Weekend"] - ww["Weekday"])
        / ww["Weekday"] * 100
    )

    ax.set_title(
        f"Weekend Revenue Is {difference:.1f}% Higher Than Weekday Revenue"
    )
    ax.set_xlabel("Day Type")
    ax.set_ylabel("Average Revenue per Outlet-Day (₹)")
    ax.set_ylim(bottom=0)

    for bar, value in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"₹{value:,}",
            ha="center",
            va="bottom"
        )

    return _finish_chart(fig)


def fix_chart2(items):
    fig, ax = plt.subplots(figsize=(8, 5))

    months = items.index.tolist()

    ax.plot(
        months,
        items["Filter Coffee"],
        color=CATEGORY_COLOURS["Filter Coffee"],
        marker="o",
        linewidth=2
    )

    ax.plot(
        months,
        items["Cold Coffee"],
        color=CATEGORY_COLOURS["Cold Coffee"],
        marker="o",
        linewidth=2
    )

    ax.set_title(
        "Filter Coffee Sales Remain Higher Than Cold Coffee Sales"
    )
    ax.set_xlabel("Month (2025)")
    ax.set_ylabel("Items Sold (cups)")
    ax.set_ylim(bottom=0)
    ax.tick_params(axis="x", rotation=45)

    last_month = months[-1]

    ax.annotate(
        "Filter Coffee",
        (last_month, items["Filter Coffee"].iloc[-1]),
        xytext=(8, 5),
        textcoords="offset points",
        color=CATEGORY_COLOURS["Filter Coffee"]
    )

    ax.annotate(
        "Cold Coffee",
        (last_month, items["Cold Coffee"].iloc[-1]),
        xytext=(8, -12),
        textcoords="offset points",
        color=CATEGORY_COLOURS["Cold Coffee"]
    )

    return _finish_chart(fig)


def fix_chart3(share):
    fig, ax = plt.subplots(figsize=(8, 5))

    ordered = share.sort_values(ascending=True)

    bars = ax.barh(
        ordered.index,
        ordered.values,
        color=PALETTE["blue"]
    )

    ax.set_title("Chennai Contributes the Largest Share of Revenue")
    ax.set_xlabel("Share of Total Revenue (%)")
    ax.set_ylabel("City")
    ax.set_xlim(left=0)

    for bar, value in zip(bars, ordered.values):
        ax.text(
            value,
            bar.get_y() + bar.get_height() / 2,
            f" {value:.1f}%",
            va="center"
        )

    return _finish_chart(fig)


def main(argv=None):
    os.makedirs("out", exist_ok=True)

    sales = load_sales()

    ww = weekday_weekend(sales)
    items = monthly_items(sales)
    share = city_share(sales)

    factor = lie_factor(ww["Weekday"], ww["Weekend"], 38000)
    honest_factor = lie_factor(ww["Weekday"], ww["Weekend"], 0)

    may = items.loc["2025-05"]
    may_ratio = round(
        may["Filter Coffee"] / may["Cold Coffee"], 2
    )

    print(
        f"Weekday Rs {ww['Weekday']}, weekend Rs {ww['Weekend']}: "
        f"lie factor {factor:.2f} (axis from 38000), {honest_factor:.1f} (axis from 0)"
    )

    print(
        f"May 2025: Filter Coffee {may['Filter Coffee']} cups, "
        f"Cold Coffee {may['Cold Coffee']} cups (ratio {may_ratio:.2f})"
    )

    city_text = ", ".join(
        f"{city} {value:.1f}%"
        for city, value in share.items()
    )
    print(f"City share: {city_text}")

    print(
        f"Contrast on white: yellow #F0E442 "
        f"{contrast_ratio('#F0E442', '#FFFFFF'):.2f}, "
        f"navy #1F3864 {contrast_ratio('#1F3864', '#FFFFFF'):.2f}"
    )

    red = simulate_deuteranopia("#D62728")
    green = simulate_deuteranopia("#2CA02C")
    blue = simulate_deuteranopia("#0072B2")
    orange = simulate_deuteranopia("#E69F00")

    print(
        f"Deuteranopia: red -> {red}, green -> {green}, "
        f"distance {colour_distance('#D62728', '#2CA02C'):.1f} "
        f"-> {colour_distance(red, green):.1f}"
    )

    print(
        f"Deuteranopia: blue -> {blue}, orange -> {orange}, "
        f"distance {colour_distance('#0072B2', '#E69F00'):.1f} "
        f"-> {colour_distance(blue, orange):.1f}"
    )

    figures = [
        fix_chart1(ww),
        fix_chart2(items),
        fix_chart3(share)
    ]

    for i, fig in enumerate(figures, start=1):
        fig.savefig(f"out/fixed{i}.png", dpi=150)
        plt.close(fig)

    return 0


if __name__ == "__main__":
    sys.exit(main())
