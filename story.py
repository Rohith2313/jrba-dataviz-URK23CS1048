
import os
import sys

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd

from charts import load_sales, SOURCE
from viz_utils import CATEGORIES, PALETTE, GREY


# AI-assisted (ChatGPT), checked by me.
# Calculate each category's percentage contribution to monthly revenue.

def monthly_mix(sales):
    data = sales.copy()

    data["month"] = data["date"].dt.strftime("%Y-%m")

    monthly_category = data.pivot_table(
        index="month",
        columns="category",
        values="revenue",
        aggfunc="sum",
        fill_value=0
    )

    monthly_category = monthly_category.reindex(
        columns=CATEGORIES,
        fill_value=0
    )

    monthly_total = monthly_category.sum(axis=1)

    percentages = monthly_category.div(
        monthly_total,
        axis=0
    ) * 100

    return percentages.round(1).sort_index()


def story_chart(mix):
    fig, ax = plt.subplots(figsize=(10, 6))

    months = mix.index.tolist()
    positions = list(range(len(months)))

    # Draw all five category lines.
    for category in CATEGORIES:

        if category == "Cold Coffee":
            colour = PALETTE["orange"]
            linewidth = 3
            zorder = 3
        else:
            colour = GREY
            linewidth = 1.8
            zorder = 2

        values = mix[category].to_numpy()

        ax.plot(
            positions,
            values,
            color=colour,
            linewidth=linewidth,
            marker="o",
            markersize=5,
            label=category,
            zorder=zorder
        )

        # Label each category at the right end of its line.
        ax.annotate(
            category,
            xy=(positions[-1], values[-1]),
            xytext=(8, 0),
            textcoords="offset points",
            color=colour,
            fontsize=8,
            va="center"
        )

    # Identify important Cold Coffee months.
    cold = mix["Cold Coffee"]

    peak_month = cold.idxmax()
    low_month = cold.idxmin()

    peak_position = months.index(peak_month)
    low_position = months.index(low_month)

    peak_value = float(cold.loc[peak_month])
    low_value = float(cold.loc[low_month])

    # Annotation 1: Cold Coffee peak.
    ax.annotate(
        f"Peak: {peak_month}\n{peak_value:.1f}%",
        xy=(peak_position, peak_value),
        xytext=(peak_position - 2.0, peak_value + 4.0),
        arrowprops=dict(
            arrowstyle="->",
            color=PALETTE["orange"],
            linewidth=1.5
        ),
        color=PALETTE["orange"],
        fontsize=9,
        fontweight="bold"
    )

    # Annotation 2: Cold Coffee lowest month.
    ax.annotate(
        f"Low: {low_month}\n{low_value:.1f}%",
        xy=(low_position, low_value),
        xytext=(low_position - 2.0, low_value + 4.0),
        arrowprops=dict(
            arrowstyle="->",
            color=PALETTE["orange"],
            linewidth=1.5
        ),
        color=PALETTE["orange"],
        fontsize=9,
        fontweight="bold"
    )

    ax.set_title(
        "Cold Coffee's Revenue Share Peaks at 19.5% in May 2025"
    )
    ax.set_xlabel("Month (2025)")
    ax.set_ylabel("Share of Monthly Revenue (%)")

    ax.set_xticks(positions)
    ax.set_xticklabels(months, rotation=45)

    ax.set_ylim(bottom=0)
    ax.set_xlim(-0.3, len(months) - 0.1)

    ax.grid(
        axis="y",
        linestyle="--",
        alpha=0.3
    )

    fig.text(
        0.01,
        0.01,
        SOURCE,
        fontsize=8
    )

    fig.tight_layout(rect=(0, 0.04, 1, 1))

    return fig


def main(argv=None):
    os.makedirs("out", exist_ok=True)

    sales = load_sales()

    mix = monthly_mix(sales)

    cold = mix["Cold Coffee"]

    january = cold.loc["2025-01"]
    peak_month = cold.idxmax()
    peak_value = cold.loc[peak_month]
    low_month = cold.idxmin()
    low_value = cold.loc[low_month]

    print(
        f"Cold Coffee share: Jan {january:.1f}%, "
        f"peak {peak_month} {peak_value:.1f}%, "
        f"low {low_month} {low_value:.1f}%"
    )

    fig = story_chart(mix)

    path = "out/story.png"

    fig.savefig(
        path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    print(f"Saved {path}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
