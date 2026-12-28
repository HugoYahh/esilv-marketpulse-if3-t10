"""Yahoo Finance provider: downloads daily closes for every configured series."""

import pandas as pd
import yfinance as yf

from src import config
from src.data.errors import DataUnavailableError


def fetch_yahoo_prices(lookback=config.LOOKBACK, interval=config.INTERVAL):
    """Return one column of closes per canonical ticker, indexed by date."""
    yahoo_to_canonical = {asset["yahoo"]: asset["ticker"] for asset in config.all_assets()}

    try:
        raw = yf.download(
            list(yahoo_to_canonical),
            period=lookback,
            interval=interval,
            auto_adjust=False,  # Match the CAC 40 price index, excluding dividends.
            progress=False,
        )
    except Exception as error:
        raise DataUnavailableError(f"Yahoo Finance request failed: {error}") from error

    if raw is None or raw.empty:
        raise DataUnavailableError("Yahoo Finance returned no data.")

    try:
        closes = raw["Close"].rename(columns=yahoo_to_canonical)
    except KeyError as error:
        raise DataUnavailableError("Yahoo Finance returned no close prices.") from error

    missing = [
        ticker
        for ticker in config.all_tickers()
        if ticker not in closes.columns or closes[ticker].isna().all()
    ]
    if missing:
        raise DataUnavailableError(f"Yahoo Finance returned no data for: {', '.join(missing)}")

    prices = closes[config.all_tickers()].astype(float)
    prices.index = pd.to_datetime(prices.index).tz_localize(None).normalize()
    prices.index.name = "date"
    prices.columns.name = None
    return prices.sort_index()
