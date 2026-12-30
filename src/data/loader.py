"""Load prices from the selected data source."""

from src import config
from src.data.errors import DataUnavailableError

SOURCE_LABELS = {
    "yahoo": "Yahoo Finance (live)",
    "sample": "SAMPLE - offline snapshot, not live data",
    "bloomberg": "Bloomberg APPROVED_SAMPLE - not live data",
}

__all__ = ["DataUnavailableError", "load_prices"]


def load_prices(source=config.DATA_SOURCE):
    """Return prices with a sorted date index and a source label."""
    if source == "yahoo":
        from src.data.yahoo import fetch_yahoo_prices

        prices = fetch_yahoo_prices()
    elif source == "sample":
        from src.data.sample import load_sample_prices

        prices = load_sample_prices()
    elif source == "bloomberg":
        from src.data.bloomberg import fetch_bloomberg_prices

        prices = fetch_bloomberg_prices()
    else:
        raise DataUnavailableError(f"Unknown data source: {source}")

    prices = prices.groupby(level="date").last()
    prices.attrs["source"] = SOURCE_LABELS[source]
    return prices
