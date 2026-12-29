"""Read and save the offline price sample."""

from pathlib import Path

import pandas as pd

from src import config
from src.data.errors import DataUnavailableError


def load_sample_prices(path=config.SAMPLE_FILE):
    """Read prices from the sample CSV."""
    try:
        prices = pd.read_csv(path, index_col="date")
        prices.index = pd.to_datetime(prices.index)
        prices = prices[config.all_tickers()].astype(float)
    except (OSError, ValueError, KeyError) as error:
        raise DataUnavailableError(f"Cannot read sample: {path}") from error

    if prices.empty or prices.index.hasnans:
        raise DataUnavailableError("Sample has no prices or contains invalid dates.")

    return prices.sort_index()


def save_sample_prices(prices, path=config.SAMPLE_FILE):
    """Save prices rounded to four decimals."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    prices.round(4).to_csv(path, index_label="date")


if __name__ == "__main__":
    from src.data.yahoo import fetch_yahoo_prices

    downloaded = fetch_yahoo_prices()
    save_sample_prices(downloaded)
    print(f"Saved {len(downloaded)} rows to {config.SAMPLE_FILE}")
