
"""Chart helper functions for Thenkoodu Kaapi reports."""

import math

PALETTE = {
    "blue": "#0072B2",
    "orange": "#E69F00",
    "green": "#009E73",
    "vermillion": "#D55E00",
    "sky": "#56B4E9",
    "purple": "#CC79A7",
    "yellow": "#F0E442",
    "black": "#000000",
}

GREY = "#B0B0B0"

CATEGORIES = [
    "Filter Coffee",
    "Cold Coffee",
    "Tiffin",
    "Snacks",
    "Sweets",
]

CATEGORY_COLOURS = {
    "Filter Coffee": "#0072B2",
    "Cold Coffee": "#E69F00",
    "Tiffin": "#009E73",
    "Snacks": "#D55E00",
    "Sweets": "#CC79A7",
}


def hex_to_rgb(colour):
    """Convert a 3-digit or 6-digit hexadecimal colour to an RGB tuple."""
    h = colour.lstrip("#")

    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)

    if len(h) != 6:
        raise ValueError("Colour must be a 3-digit or 6-digit hex value")

    return (
        int(h[0:2], 16),
        int(h[2:4], 16),
        int(h[4:6], 16),
    )


def rgb_to_hex(rgb):
    """Convert an RGB tuple to a hexadecimal colour."""
    return "#" + "".join(f"{int(v):02X}" for v in rgb)


def format_inr(amount):
    """Format a number as Indian Rupees using Indian digit grouping."""
    n = int(round(amount))
    sign = "-" if n < 0 else ""
    digits = str(abs(n))

    if len(digits) > 3:
        last_three = digits[-3:]
        remaining = digits[:-3]
        groups = []

        while len(remaining) > 2:
            groups.insert(0, remaining[-2:])
            remaining = remaining[:-2]

        if remaining:
            groups.insert(0, remaining)

        formatted = ",".join(groups + [last_three])
    else:
        formatted = digits

    return f"{sign}₹{formatted}"


def nice_ceiling(x):
    """Return the next suitable rounded-up axis limit."""
    exp = math.floor(math.log10(x))
    f = x / 10 ** exp

    for step in (1, 2, 2.5, 5, 10):
        if f <= step:
            return step * 10 ** exp


def pct_share(values):
    """Convert values into percentage shares of their total."""
    total = sum(values)

    if total == 0:
        raise ValueError("total is 0")

    return [round(v / total * 100, 1) for v in values]


def moving_average(values, window=7):
    """Calculate a trailing moving average."""
    out = []

    for i in range(len(values)):
        if i < window - 1:
            out.append(None)
        else:
            part = values[i - window + 1:i + 1]
            out.append(round(sum(part) / window, 2))

    return out


def scale_colour(value, vmin, vmax, low="#FFFFFF", high="#0072B2"):
    """Interpolate between two colours based on a value."""
    if vmax == vmin:
        raise ValueError("vmax and vmin must be different")

    t = (value - vmin) / (vmax - vmin)
    t = min(1, max(0, t))

    a = hex_to_rgb(low)
    b = hex_to_rgb(high)

    return rgb_to_hex(
        round(a[i] + (b[i] - a[i]) * t)
        for i in range(3)
    )
