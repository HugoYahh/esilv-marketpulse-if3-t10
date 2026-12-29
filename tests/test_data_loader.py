import pandas as pd
import pytest

from src.data import yahoo
from src.data.loader import DataUnavailableError, load_prices
from src.data.sample import load_sample_prices, save_sample_prices


def test_sample_source_follows_the_contract():
    prices = load_prices("sample")
    assert list(prices.columns) == ["FCHI", "TTE", "MC"]
    assert isinstance(prices.index, pd.DatetimeIndex)
    assert prices.index.name == "date"
    assert prices.index.is_monotonic_increasing
    assert prices.index.is_unique
    assert len(prices) > 200
    assert "SAMPLE" in prices.attrs["source"]
    assert "not live" in prices.attrs["source"]


def test_yahoo_source_label(monkeypatch, sample_prices):
    monkeypatch.setattr(yahoo, "fetch_yahoo_prices", lambda: sample_prices)
    prices = load_prices("yahoo")
    assert prices.attrs["source"] == "Yahoo Finance (live)"
    assert list(prices.columns) == ["FCHI", "TTE", "MC"]


def test_unknown_source_raises():
    with pytest.raises(DataUnavailableError):
        load_prices("excel")


def test_save_and_read_sample(tmp_path, sample_prices):
    path = tmp_path / "prices.csv"
    save_sample_prices(sample_prices, path)
    prices = load_sample_prices(path)
    pd.testing.assert_frame_equal(prices, sample_prices)


def test_missing_sample_raises(tmp_path):
    with pytest.raises(DataUnavailableError):
        load_sample_prices(tmp_path / "missing.csv")
