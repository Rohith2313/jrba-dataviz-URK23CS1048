
import pytest

from viz_utils import hex_to_rgb


def test_hex_to_rgb_with_hash():
    assert hex_to_rgb("#E69F00") == (230, 159, 0)


def test_hex_to_rgb_without_hash():
    assert hex_to_rgb("E69F00") == (230, 159, 0)


def test_hex_to_rgb_three_digit_with_hash():
    assert hex_to_rgb("#fff") == (255, 255, 255)


def test_hex_to_rgb_three_digit_without_hash():
    assert hex_to_rgb("fff") == (255, 255, 255)
