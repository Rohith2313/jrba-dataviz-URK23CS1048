
import os
import sys

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from charts import load_sales, load_bills
from viz_utils import CATEGORY_COLOURS, PALETTE, format_inr


# AI-assisted (ChatGPT), checked by me.
# Return all outlet choices, with the combined view first.

def outlet_options(sales):
    outlets = sorted(sales["outlet"].dropna().unique().tolist())
    return ["All outlets"] + outlets


def panel_data(sales, bills, outlet="All outlets"):
    if outlet != "All outlets":
        sales = sales[sales["outlet"] == outlet]
        bills = bills[bills["outlet"] == outlet]

    # Monthly revenue
    monthly = (
        sales.assign(month=sales["date"].dt.strftime("%Y-%m"))
        .groupby("month")["revenue"]
        .sum()
        .astype(int)
        .sort_index()
    )

    # Revenue by category, smallest first
    cats = (
        sales.groupby("category")["revenue"]
        .sum()
        .reindex(CATEGORY_COLOURS.keys(), fill_value=0)
        .astype(int)
        .sort_values(ascending=True)
    )

    # Bill counts by weekday and hour
    day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    hours = list(range(6, 23))

    bill_data = bills.copy()
    bill_data["day"] = bill_data["date"].dt.day_of_week

    heat = pd.crosstab(
        bill_data["day"],
        bill_data["hour"]
    )

    heat = heat.reindex(
        index=range(7),
        columns=hours,
        fill_value=0
    )

    heat.index = day_names
    heat.columns.name = "Hour"

    return monthly, cats, heat


def build_dashboard(sales, bills):
    options = outlet_options(sales)

    fig = make_subplots(
        rows=2,
        cols=2,
        specs=[
            [{"colspan": 2}, None],
            [{}, {}]
        ],
        subplot_titles=(
            "Monthly Revenue",
            "Revenue by Category",
            "Customer Activity by Day and Hour"
        ),
        vertical_spacing=0.14,
        horizontal_spacing=0.12
    )

    # Add three traces for every outlet option.
    for option_index, option in enumerate(options):
        monthly, cats, heat = panel_data(
            sales,
            bills,
            option
        )

        visible = option_index == 0

        # Trace 1: Monthly revenue line
        fig.add_trace(
            go.Scatter(
                x=monthly.index.tolist(),
                y=monthly.values.tolist(),
                mode="lines+markers",
                name=option,
                visible=visible,
                showlegend=False,
                line=dict(
                    color=PALETTE["blue"],
                    width=2
                ),
                marker=dict(size=7),
                customdata=[
                    format_inr(value)
                    for value in monthly.values
                ],
                hovertemplate=(
                    "Month: %{x}<br>"
                    "Revenue: %{customdata}"
                    "<extra></extra>"
                )
            ),
            row=1,
            col=1
        )

        # Trace 2: Revenue by category
        fig.add_trace(
            go.Bar(
                x=cats.values.tolist(),
                y=cats.index.tolist(),
                orientation="h",
                name=option,
                visible=visible,
                showlegend=False,
                marker=dict(
                    color=[
                        CATEGORY_COLOURS[category]
                        for category in cats.index
                    ]
                ),
                customdata=[
                    format_inr(value)
                    for value in cats.values
                ],
                hovertemplate=(
                    "Category: %{y}<br>"
                    "Revenue: %{customdata}"
                    "<extra></extra>"
                )
            ),
            row=2,
            col=1
        )

        # Trace 3: Customer activity heatmap
        fig.add_trace(
            go.Heatmap(
                z=heat.values.tolist(),
                x=heat.columns.tolist(),
                y=heat.index.tolist(),
                name=option,
                visible=visible,
                showlegend=False,
                colorscale=[
                    [0, "#FFFFFF"],
                    [1, PALETTE["blue"]]
                ],
                showscale=True,
                colorbar=dict(title="Bills"),
                hovertemplate=(
                    "Day: %{y}<br>"
                    "Hour: %{x}:00<br>"
                    "Bills: %{z}"
                    "<extra></extra>"
                )
            ),
            row=2,
            col=2
        )

    # Create a dropdown button for each outlet.
    buttons = []

    for option_index, option in enumerate(options):
        visibility = [False] * (len(options) * 3)

        start = option_index * 3
        visibility[start:start + 3] = [True, True, True]

        buttons.append(
            dict(
                label=option,
                method="update",
                args=[
                    {"visible": visibility},
                    {
                        "title.text":
                            f"Thenkoodu Kaapi Dashboard – {option}"
                    }
                ]
            )
        )

    fig.update_layout(
        title=dict(
            text="Thenkoodu Kaapi Dashboard – All outlets",
            x=0.5,
            xanchor="center"
        ),
        updatemenus=[
            dict(
                buttons=buttons,
                direction="down",
                showactive=True,
                x=1.0,
                xanchor="right",
                y=1.18,
                yanchor="top"
            )
        ],
        height=800,
        template="plotly_white",
        margin=dict(t=150, b=80),
        barmode="group"
    )

    fig.update_xaxes(
        title_text="Month (2025)",
        row=1,
        col=1
    )

    fig.update_yaxes(
        title_text="Revenue (₹)",
        rangemode="tozero",
        row=1,
        col=1
    )

    fig.update_xaxes(
        title_text="Revenue (₹)",
        rangemode="tozero",
        row=2,
        col=1
    )

    fig.update_yaxes(
        title_text="Category",
        row=2,
        col=1
    )

    fig.update_xaxes(
        title_text="Hour of Day",
        tickmode="array",
        tickvals=list(range(6, 23)),
        row=2,
        col=2
    )

    fig.update_yaxes(
        title_text="Day of Week",
        autorange="reversed",
        row=2,
        col=2
    )

    return fig


def write_dashboard(fig, path="docs/index.html"):
    folder = os.path.dirname(path)

    if folder:
        os.makedirs(folder, exist_ok=True)

    fig.write_html(
        path,
        include_plotlyjs="cdn",
        full_html=True
    )

    return path


def main(argv=None):
    sales = load_sales()
    bills = load_bills()

    fig = build_dashboard(sales, bills)

    path = write_dashboard(fig)

    options = outlet_options(sales)

    print(
        f"Dashboard: {len(fig.data)} traces, "
        f"{len(options)} outlet options"
    )

    size_kb = os.path.getsize(path) / 1024

    print(f"Saved {path} ({size_kb:.1f} KB)")

    return 0


if __name__ == "__main__":
    sys.exit(main())
