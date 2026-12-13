
import pytest

from viz_utils import (
    hex_to_rgb,
    rgb_to_hex,
    format_inr,
    nice_ceiling,
    pct_share,
    moving_average,
    scale_colour,
)


# 1. HEX TO RGB TESTS

def test_hex_to_rgb_with_hash():
    assert hex_to_rgb("#E69F00") == (230, 159, 0)


def test_hex_to_rgb_without_hash():
    assert hex_to_rgb("E69F00") == (230, 159, 0)


def test_hex_to_rgb_three_digit():
    assert hex_to_rgb("#fff") == (255, 255, 255)


def test_hex_to_rgb_invalid_length():
    with pytest.raises(ValueError):
        hex_to_rgb("#12")


# 2. RGB TO HEX TESTS

def test_rgb_to_hex():
    assert rgb_to_hex((230, 159, 0)) == "#E69F00"


def test_rgb_to_hex_black():
    assert rgb_to_hex((0, 0, 0)) == "#000000"


# 3. FORMAT INR TESTS

def test_format_inr_lakhs():
    assert format_inr(1234567) == "₹12,34,567"


def test_format_inr_hundreds():
    assert format_inr(999) == "₹999"


def test_format_inr_thousands():
    assert format_inr(1500) == "₹1,500"


def test_format_inr_negative():
    assert format_inr(-1500) == "-₹1,500"


def test_format_inr_rounding():
    assert format_inr(1234.6) == "₹1,235"


def test_format_inr_zero():
    assert format_inr(0) == "₹0"


# 4. NICE CEILING TESTS

def test_nice_ceiling_exact_value():
    assert nice_ceiling(250) == 250


def test_nice_ceiling_rounds_up():
    assert nice_ceiling(251) == 500


# 5. PERCENTAGE SHARE TESTS

def test_pct_share_correct_total():
    assert pct_share([1, 1, 2]) == [25.0, 25.0, 50.0]


def test_pct_share_multiple_values():
    assert pct_share([10, 20, 30]) == [16.7, 33.3, 50.0]


def test_pct_share_zero_total():
    with pytest.raises(ValueError):
        pct_share([0, 0, 0])


# 6. MOVING AVERAGE TESTS

def test_moving_average_window_three():
    assert moving_average(
        [10, 20, 30, 40, 50], window=3
    ) == [None, None, 20.0, 30.0, 40.0]


def test_moving_average_default_window():
    result = moving_average([10, 20, 30, 40, 50, 60, 70])
    assert result == [None, None, None, None, None, None, 40.0]


# 7. SCALE COLOUR TESTS

def test_scale_colour_minimum():
    assert scale_colour(10, 10, 20) == "#FFFFFF"


def test_scale_colour_maximum():
    assert scale_colour(20, 10, 20) == "#0072B2"


def test_scale_colour_equal_range_raises_error():
    with pytest.raises(ValueError):
        scale_colour(10, 10, 10)
