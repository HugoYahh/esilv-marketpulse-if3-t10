import pytest

from src.data.bloomberg import ACCESS_MODE, fetch_bloomberg_prices
from src.data.errors import DataUnavailableError
from src.data.loader import load_prices


def test_bloomberg_sample_follows_the_contract():
    prices = fetch_bloomberg_prices()
    assert list(prices.columns) == ["FCHI", "TTE", "MC"]
    assert prices.index.name == "date"
    assert prices.index.is_monotonic_increasing
    assert len(prices) == 5
    assert prices.loc["2026-01-09", "MC"] == 735.0


def test_bloomberg_is_never_presented_as_live():
    assert ACCESS_MODE == "APPROVED_SAMPLE"
    prices = load_prices("bloomberg")
    assert "not live" in prices.attrs["source"]
    assert list(prices.columns) == ["FCHI", "TTE", "MC"]


def test_missing_bloomberg_sample(tmp_path):
    with pytest.raises(DataUnavailableError):
        fetch_bloomberg_prices(tmp_path / "missing.json")
