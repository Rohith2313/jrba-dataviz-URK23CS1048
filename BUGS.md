# BUGS.md – Visualization Helper Bug Fixes

**Project:** Thenkoodu Kaapi – Data Visualization Developer Assessment  
**Student:** Rohith R  
**Register Number:** URK23CS1048

This document records the six bugs identified and fixed in `viz_utils.py`. Each correction was committed separately and tested.

## Bug 1 – Hexadecimal Colour Parsing

**Problem:** The original `hex_to_rgb()` function did not correctly handle hexadecimal colours with a leading `#` or shorthand three-character notation.

**Fix:** Updated the function to remove the leading `#`, expand three-character shorthand into six characters, validate the input length, and convert the hexadecimal pairs into RGB values.

**Commit:** `8c75447` – Fix: handle prefixed and shorthand hex colours

**Test coverage:** Prefixed hex, unprefixed hex, shorthand hex, and invalid-length input.

## Bug 2 – Indian Currency Formatting

**Problem:** The original `format_inr()` function used incorrect currency-symbol encoding and did not apply Indian digit grouping.

**Fix:** Corrected the rupee symbol and implemented Indian number grouping, including thousands, lakhs, and crores.

**Commit:** `79415d0` – Fix: format currency using Indian digit grouping

**Test coverage:** Lakhs, hundreds, thousands, negative values, rounding, and zero.

## Bug 3 – Nice Ceiling Calculation

**Problem:** The original `nice_ceiling()` function incorrectly moved exact multiples of a selected step to the next step.

**Fix:** Corrected the comparison so that an input already equal to a nice step remains unchanged.

**Commit:** `5316ccd` – Fix: preserve exact nice ceiling values

**Test coverage:** Exact nice values and values requiring rounding up.

## Bug 4 – Percentage Share Calculation

**Problem:** The original `pct_share()` function calculated percentages using the maximum value rather than the sum of all values.

**Fix:** Changed the denominator to the total sum of the supplied values. Added error handling for a zero total.

**Commit:** `c9aaa8a` – Fix: calculate percentage shares from total

**Test coverage:** Correct total-based percentages, multiple values, and zero-total error handling.

## Bug 5 – Moving Average Window Boundaries

**Problem:** The original `moving_average()` function selected an incorrect slice that excluded the current value and produced incorrect window boundaries.

**Fix:** Corrected the slice to include the current index and the preceding values within the requested window.

**Commit:** `95ad29c` – Fix: correct moving average window boundaries

**Test coverage:** Three-value moving average window and default window behaviour.

## Bug 6 – Colour Scaling Interpolation

**Problem:** The original `scale_colour()` function used `vmax` as the interpolation denominator instead of the difference between the maximum and minimum values.

**Fix:** Corrected the interpolation formula to use `(value - vmin) / (vmax - vmin)`. Added error handling for equal minimum and maximum values.

**Commit:** `aa3d62a` – Fix: correct colour interpolation range

**Test coverage:** Minimum value, maximum value, and equal-range error handling.

## Test Summary

The six helper functions are tested in `tests/test_dv.py`.

Additional project integration tests are available in `tests/test_project.py`.

**Total automated tests: 31**

**Latest local test result:** 31 passed.

**GitHub Actions:** Python Tests workflow completed successfully on the `main` branch.

[View GitHub Actions](https://github.com/Rohith2313/jrba-dataviz-URK23CS1048/actions)