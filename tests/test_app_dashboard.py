import pandas as pd
import pytest

from src.app import dashboard
from src.data.loader import DataUnavailableError


@pytest.fixture(autouse=True)
def reset_cache():
    dashboard._cache.update(prices=None, loaded_at=0.0, notes=[])
    yield
    dashboard._cache.update(prices=None, loaded_at=0.0, notes=[])


def warning_messages(banner):
    return [item.children for item in banner.children[1].children]


def test_period_start():
    end = pd.Timestamp("2026-12-18")

    assert dashboard.period_start(end, "3M") == pd.Timestamp("2026-09-18")
    assert dashboard.period_start(end, "1Y") == pd.Timestamp("2025-12-18")


def test_render_with_data(monkeypatch, sample_prices):
    sample_prices.attrs["source"] = "SAMPLE"
    monkeypatch.setattr(dashboard, "load_prices", lambda source: sample_prices)

    info, warnings, figure, cards = dashboard.render("1Y", "base100")

    assert "Source: SAMPLE" in info
    assert "Common dates: 5" in info
    assert warnings is None
    assert len(figure.data) == len(cards) == 3
    assert figure.data[0].y[0] == 100


def test_period_and_metric_controls(monkeypatch, sample_prices):
    sample_prices.index = pd.to_datetime(
        ["2026-01-05", "2026-01-06", "2026-03-01", "2026-03-02", "2026-03-03"]
    )
    monkeypatch.setattr(dashboard, "load_prices", lambda source: sample_prices)

    info, _, figure, cards = dashboard.update_dashboard("1M", "cumulative", 0)

    assert "Common dates: 3" in info
    assert len(cards) == 3
    assert len(figure.data[0].y) == 3
    assert figure.data[0].y[0] == 0
    assert "Cumulative return" in figure.layout.title.text


def test_fallback_to_sample(monkeypatch, sample_prices):
    calls = []

    def loader(source):
        calls.append(source)
        if source == "yahoo":
            raise DataUnavailableError("offline")
        sample_prices.attrs["source"] = "SAMPLE"
        return sample_prices

    monkeypatch.setattr(dashboard.config, "DATA_SOURCE", "yahoo")
    monkeypatch.setattr(dashboard, "load_prices", loader)

    info, warnings, figure, cards = dashboard.render("1Y", "base100")

    assert "Source: SAMPLE" in info
    assert any("offline SAMPLE" in message for message in warning_messages(warnings))
    assert len(figure.data) == len(cards) == 3
    dashboard.render("3M", "cumulative")
    assert calls == ["yahoo", "sample"]


def test_cache_refresh(monkeypatch, sample_prices):
    calls = []

    def loader(source):
        calls.append(source)
        return sample_prices

    monkeypatch.setattr(dashboard, "load_prices", loader)
    dashboard.get_prices()
    dashboard.get_prices()
    assert len(calls) == 1

    dashboard._cache["loaded_at"] -= dashboard.REFRESH_MINUTES * 60 + 1
    dashboard.get_prices()
    assert len(calls) == 2


def test_no_data_at_all(monkeypatch):
    def loader(source):
        raise DataUnavailableError("nothing")

    monkeypatch.setattr(dashboard, "load_prices", loader)

    info, warnings, figure, cards = dashboard.render("1Y", "base100")

    assert info == "No data to display."
    assert "nothing" in warning_messages(warnings)
    assert figure == {}
    assert cards == []


def test_short_period(monkeypatch, sample_prices):
    monkeypatch.setattr(dashboard, "load_prices", lambda source: sample_prices.iloc[:1])

    info, warnings, figure, cards = dashboard.render("1Y", "base100")

    assert info == "No data to display."
    assert any("Fewer than two dates" in message for message in warning_messages(warnings))
    assert figure == {}
    assert cards == []


def test_quality_warnings(monkeypatch, prices_with_gaps):
    monkeypatch.setattr(dashboard, "load_prices", lambda source: prices_with_gaps)

    info, warnings, figure, cards = dashboard.render("1Y", "base100")

    assert "Common dates: 3" in info
    messages = warning_messages(warnings)
    assert any("missing value" in message for message in messages)
    assert any("2 date(s) dropped" in message for message in messages)
    assert len(figure.data) == len(cards) == 3


@pytest.mark.parametrize("price", [0.0, -1.0, float("inf")])
def test_invalid_price(monkeypatch, sample_prices, price):
    sample_prices.iloc[0, 0] = price
    monkeypatch.setattr(dashboard, "load_prices", lambda source: sample_prices)

    info, warnings, figure, cards = dashboard.render("1Y", "base100")

    assert info == "No data to display."
    assert warnings is not None
    assert figure == {}
    assert cards == []


def test_missing_series(monkeypatch, sample_prices):
    prices = sample_prices.iloc[:, :2]
    monkeypatch.setattr(dashboard, "load_prices", lambda source: prices)

    info, warnings, figure, cards = dashboard.render("1Y", "base100")

    assert info == "No data to display."
    assert any("Missing series" in message for message in warning_messages(warnings))
    assert figure == {}
    assert cards == []


def test_nan_kpi_is_displayed_as_na(monkeypatch, sample_prices):
    snapshot = dashboard.build_snapshot(sample_prices)
    snapshot["kpis"][dashboard.config.BENCHMARK["ticker"]]["sharpe"] = float("nan")
    monkeypatch.setattr(dashboard, "build_snapshot", lambda *args, **kwargs: snapshot)
    monkeypatch.setattr(dashboard, "load_prices", lambda source: sample_prices)

    _, _, _, cards = dashboard.render("1Y", "base100")

    assert "n/a" in str(cards[0])
    assert "nan" not in str(cards[0]).lower()
