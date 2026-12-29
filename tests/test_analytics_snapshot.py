import pytest

from src.analytics.snapshot import NotEnoughDataError, build_snapshot


def test_snapshot_follows_the_contract(sample_prices):
    sample_prices.attrs["source"] = "test"

    snapshot = build_snapshot(sample_prices)

    assert set(snapshot) == {"meta", "base100", "cumulative", "kpis", "warnings"}
    assert snapshot["meta"]["source"] == "test"
    assert snapshot["meta"]["common_dates"] == 5
    assert list(snapshot["base100"].columns) == ["FCHI", "TTE", "MC"]


def test_kpis_against_hand_computed_values(sample_prices):
    kpis = build_snapshot(sample_prices)["kpis"]

    assert kpis["FCHI"]["total_return_pct"] == pytest.approx(3.0)
    assert kpis["FCHI"]["excess_vs_benchmark_pts"] is None
    assert kpis["TTE"]["excess_vs_benchmark_pts"] == pytest.approx(2.0)
    assert kpis["MC"]["excess_vs_benchmark_pts"] == pytest.approx(2.0)


def test_gaps_produce_a_warning(prices_with_gaps):
    snapshot = build_snapshot(prices_with_gaps)

    assert snapshot["meta"]["dropped_dates"] == ["2026-01-06", "2026-01-08"]
    assert len(snapshot["warnings"]) == 1


def test_period_filter(sample_prices):
    snapshot = build_snapshot(sample_prices, start="2026-01-06", end="2026-01-08")

    assert snapshot["meta"]["start"] == "2026-01-06"
    assert snapshot["meta"]["end"] == "2026-01-08"
    assert snapshot["meta"]["common_dates"] == 3
    assert (snapshot["base100"].iloc[0] == 100).all()


def test_not_enough_dates(sample_prices):
    with pytest.raises(NotEnoughDataError):
        build_snapshot(sample_prices, start="2026-01-09")
