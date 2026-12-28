"""Yahoo Finance price data."""

import pandas as pd
import yfinance as yf

from src import config
from src.data.errors import DataUnavailableError


def fetch_yahoo_prices(lookback=config.LOOKBACK, interval=config.INTERVAL):
    """Download closing prices for each ticker."""
    ticker_map = {}
    for asset in config.all_assets():
        ticker_map[asset["yahoo"]] = asset["ticker"]

    try:
        raw = yf.download(
            list(ticker_map),
            period=lookback,
            interval=interval,
            auto_adjust=False,  # Exclude dividends.
            progress=False,
        )
    except Exception as error:
        raise DataUnavailableError(f"Yahoo Finance request failed: {error}") from error

    if raw is None or raw.empty:
        raise DataUnavailableError("Yahoo Finance returned no data.")

    try:
        closes = raw["Close"].rename(columns=ticker_map)
    except KeyError as error:
        raise DataUnavailableError("Yahoo Finance returned no close prices.") from error

    tickers = config.all_tickers()
    missing = []
    for ticker in tickers:
        if ticker not in closes.columns or closes[ticker].isna().all():
            missing.append(ticker)

    if missing:
        raise DataUnavailableError(f"Yahoo Finance returned no data for: {', '.join(missing)}")

    prices = closes[tickers].astype(float)
    prices.index = pd.to_datetime(prices.index).tz_localize(None)
    prices = prices.sort_index(kind="stable")
    prices.index = prices.index.normalize()
    prices.index.name = "date"
    prices.columns.name = None
    return prices.groupby(level="date").last()
