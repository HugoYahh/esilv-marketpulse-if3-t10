import pandas as pd
import pytest

from src.data import yahoo
from src.data.errors import DataUnavailableError


def fake_download(tickers, **kwargs):
    """Mimic yf.download: MultiIndex columns (field, Yahoo ticker)."""
    assert tickers == ["^FCHI", "TTE.PA", "MC.PA"]
    assert kwargs["period"] == "1y"
    assert kwargs["interval"] == "1d"
    assert kwargs["auto_adjust"] is False
    dates = pd.to_datetime(["2026-01-06", "2026-01-05"])
    columns = pd.MultiIndex.from_product([["Close", "Volume"], tickers])
    values = [[7575.0, 61.2, 693.0, 0, 0, 0], [7500.0, 60.0, 700.0, 0, 0, 0]]
    return pd.DataFrame(values, index=dates, columns=columns)


def test_yahoo_prices_follow_the_contract(monkeypatch):
    monkeypatch.setattr(yahoo.yf, "download", fake_download)

    prices = yahoo.fetch_yahoo_prices()

    assert list(prices.columns) == ["FCHI", "TTE", "MC"]
    assert prices.index.name == "date"
    assert prices.index.is_monotonic_increasing
    assert prices.loc["2026-01-05", "TTE"] == 60.0


def test_empty_answer_raises(monkeypatch):
    monkeypatch.setattr(yahoo.yf, "download", lambda tickers, **kwargs: pd.DataFrame())

    with pytest.raises(DataUnavailableError):
        yahoo.fetch_yahoo_prices()


def test_network_error_raises(monkeypatch):
    def broken(tickers, **kwargs):
        raise ConnectionError("no network")

    monkeypatch.setattr(yahoo.yf, "download", broken)

    with pytest.raises(DataUnavailableError):
        yahoo.fetch_yahoo_prices()


def test_missing_close_field_raises(monkeypatch):
    def missing_close(tickers, **kwargs):
        return fake_download(tickers, **kwargs).drop(columns="Close", level=0)

    monkeypatch.setattr(yahoo.yf, "download", missing_close)

    with pytest.raises(DataUnavailableError, match="no close prices"):
        yahoo.fetch_yahoo_prices()


def test_missing_ticker_raises(monkeypatch):
    def missing_ticker(tickers, **kwargs):
        return fake_download(tickers, **kwargs).drop(columns="MC.PA", level=1)

    monkeypatch.setattr(yahoo.yf, "download", missing_ticker)

    with pytest.raises(DataUnavailableError, match="MC"):
        yahoo.fetch_yahoo_prices()


def test_empty_series_raises(monkeypatch):
    def empty_series(tickers, **kwargs):
        raw = fake_download(tickers, **kwargs)
        raw[("Close", "MC.PA")] = float("nan")
        return raw

    monkeypatch.setattr(yahoo.yf, "download", empty_series)

    with pytest.raises(DataUnavailableError, match="MC"):
        yahoo.fetch_yahoo_prices()


def test_duplicate_dates_are_merged(monkeypatch):
    def duplicate_day(tickers, **kwargs):
        raw = fake_download(tickers, **kwargs)
        late = raw.iloc[[1]].copy()
        late.index = pd.to_datetime(["2026-01-05 16:30"])
        late[("Close", "TTE.PA")] = 62.0
        late[("Close", "MC.PA")] = float("nan")
        return pd.concat([late, raw])

    monkeypatch.setattr(yahoo.yf, "download", duplicate_day)

    prices = yahoo.fetch_yahoo_prices()

    assert prices.index.is_unique
    assert len(prices) == 2
    assert prices.index.is_monotonic_increasing
    assert prices.loc["2026-01-05", "TTE"] == 62.0
    assert prices.loc["2026-01-05", "MC"] == 700.0
