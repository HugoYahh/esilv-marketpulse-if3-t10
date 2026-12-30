"""MarketPulse Dash app: python -m src.app.dashboard."""

import time

import pandas as pd
from dash import Dash, Input, Output

from src import config
from src.analytics.snapshot import NotEnoughDataError, build_snapshot
from src.app.components import kpi_cards, warning_banner
from src.app.figures import comparison_figure
from src.app.layout import PERIODS, REFRESH_MINUTES, build_layout
from src.data.loader import DataUnavailableError, load_prices
from src.data.quality import check_prices

_cache = {"prices": None, "loaded_at": 0.0, "notes": []}


def get_prices():
    """Load prices at most once per refresh period, falling back to the sample."""
    if _cache["prices"] is not None and time.time() - _cache["loaded_at"] < REFRESH_MINUTES * 60:
        return _cache["prices"], _cache["notes"]

    notes = []
    try:
        prices = load_prices(config.DATA_SOURCE)
    except DataUnavailableError as error:
        if config.DATA_SOURCE == "sample":
            raise
        notes.append(f"Live data unavailable ({error}). Showing the offline SAMPLE instead.")
        prices = load_prices("sample")

    _cache.update(prices=prices, loaded_at=time.time(), notes=notes)
    return prices, notes


def period_start(end, period):
    """First date of the selected period, counted back from the last date."""
    return end - pd.DateOffset(months=PERIODS[period])


def no_data(messages):
    """Clear the chart and cards while showing the reason."""
    return "No data to display.", warning_banner(messages), {}, []


def render(period, metric):
    """Return info, warnings, figure and KPI cards for the selected controls."""
    try:
        prices, notes = get_prices()
    except DataUnavailableError as error:
        return no_data([str(error)])

    messages = notes + check_prices(prices)
    if prices.empty or not set(config.all_tickers()).issubset(prices.columns):
        return no_data(messages)

    # Incomplete dates can be aligned, but invalid prices must not feed the KPIs.
    if prices.isin([float("inf"), float("-inf")]).any().any():
        return no_data(messages + ["Non-finite prices."])
    if prices.index.has_duplicates or (prices <= 0).any().any():
        return no_data(messages)

    try:
        snapshot = build_snapshot(prices, start=period_start(prices.index.max(), period))
    except NotEnoughDataError as error:
        return no_data(messages + [str(error)])

    meta = snapshot["meta"]
    info = (
        f"Source: {meta['source']} | Period: {meta['start']} to {meta['end']} | "
        f"Frequency: {meta['frequency']} | Common dates: {meta['common_dates']}"
    )
    # Display missing KPIs as n/a, including NaN values.
    for kpis in snapshot["kpis"].values():
        for key, value in kpis.items():
            if pd.isna(value):
                kpis[key] = None

    messages += snapshot["warnings"]
    return info, warning_banner(messages), comparison_figure(snapshot, metric), kpi_cards(snapshot)


app = Dash(__name__, title="MarketPulse")
app.layout = build_layout()


@app.callback(
    Output("data-info", "children"),
    Output("warnings", "children"),
    Output("comparison-chart", "figure"),
    Output("kpi-cards", "children"),
    Input("period", "value"),
    Input("metric", "value"),
    Input("refresh", "n_intervals"),
)
def update_dashboard(period, metric, _n_intervals):
    return render(period, metric)


def main():
    app.run(debug=False)


if __name__ == "__main__":
    main()
