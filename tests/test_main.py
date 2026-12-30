import pytest

from src import main as cli


def test_main_prints_every_series(monkeypatch, capsys, sample_prices):
    monkeypatch.setattr(cli, "load_prices", lambda source: sample_prices)

    assert cli.main() == 0
    output = capsys.readouterr().out
    assert "5 common dates" in output
    for asset in cli.config.all_assets():
        assert asset["name"] in output


def test_main_reports_unavailable_data(monkeypatch, capsys):
    def fail(source):
        raise cli.DataUnavailableError("Yahoo is not responding")

    monkeypatch.setattr(cli, "load_prices", fail)

    assert cli.main() == 1
    assert "Data unavailable" in capsys.readouterr().out


def test_main_reports_not_enough_dates(monkeypatch, capsys, sample_prices):
    monkeypatch.setattr(cli, "load_prices", lambda source: sample_prices.iloc[:1])

    assert cli.main() == 1
    assert "Data unavailable" in capsys.readouterr().out


def test_format_kpi():
    assert cli.format_kpi(3.14159, " %") == "+3.14 %"
    assert cli.format_kpi(-2, " pts") == "-2.00 pts"
    assert cli.format_kpi(None, " %") == "n/a"


@pytest.mark.parametrize("price", [0.0, -1.0, float("inf")])
def test_main_rejects_invalid_prices(monkeypatch, capsys, sample_prices, price):
    sample_prices.iloc[0, 0] = price
    monkeypatch.setattr(cli, "load_prices", lambda source: sample_prices)

    assert cli.main() == 1
    assert "invalid prices" in capsys.readouterr().out
