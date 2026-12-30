import pandas as pd

from src.data.quality import check_prices


def test_clean_prices_have_no_warning(sample_prices):
    assert check_prices(sample_prices) == []


def test_missing_values_are_reported(prices_with_gaps):
    warnings = check_prices(prices_with_gaps)
    assert "TTE: 1 missing value(s)." in warnings
    assert "FCHI: 1 missing value(s)." in warnings


def test_negative_price_is_reported(sample_prices):
    sample_prices.loc["2026-01-07", "MC"] = -1.0
    assert "MC: zero or negative prices." in check_prices(sample_prices)


def test_zero_price_is_reported(sample_prices):
    sample_prices.loc["2026-01-07", "TTE"] = 0.0
    assert "TTE: zero or negative prices." in check_prices(sample_prices)


def test_long_gap_is_reported(sample_prices):
    later = sample_prices.iloc[[-1]].copy()
    later.index = pd.to_datetime(["2026-02-01"])
    prices = pd.concat([sample_prices, later])
    assert "1 gap(s) longer than 5 days between dates." in check_prices(prices)


def test_duplicate_dates_are_reported(sample_prices):
    prices = pd.concat([sample_prices, sample_prices.iloc[[-1]]])
    assert "1 duplicated date(s)." in check_prices(prices)


def test_missing_series_is_reported(sample_prices):
    prices = sample_prices.drop(columns=["MC"])
    assert "Missing series: MC." in check_prices(prices)


def test_quality_check_does_not_change_prices(prices_with_gaps):
    original = prices_with_gaps.copy()
    check_prices(prices_with_gaps)
    pd.testing.assert_frame_equal(prices_with_gaps, original)


def test_empty_prices():
    assert check_prices(pd.DataFrame()) == ["No price data."]
