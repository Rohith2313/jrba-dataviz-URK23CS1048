
from viz_utils import format_inr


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
