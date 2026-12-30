import json

import pandas as pd

from src import config
from src.data.errors import DataUnavailableError

ACCESS_MODE = "APPROVED_SAMPLE"
BLOOMBERG_SAMPLE_FILE = config.ROOT_DIR / "data" / "sample" / "bloomberg_sample.json"


def fetch_bloomberg_prices(path=BLOOMBERG_SAMPLE_FILE):
    """Return the Bloomberg teaching sample as daily closing prices."""
    if ACCESS_MODE != "APPROVED_SAMPLE":
        raise DataUnavailableError("Live Bloomberg connection is not configured.")

    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise DataUnavailableError(f"Cannot read Bloomberg sample: {error}") from error

    bloomberg_to_canonical = {asset["bloomberg"]: asset["ticker"] for asset in config.all_assets()}
    columns = {}
    for series in payload["series"]:
        ticker = bloomberg_to_canonical.get(series["security"])
        if ticker is not None:
            columns[ticker] = {row["date"]: row["PX_LAST"] for row in series["data"]}

    missing = [ticker for ticker in config.all_tickers() if ticker not in columns]
    if missing:
        raise DataUnavailableError(f"Bloomberg sample has no data for: {', '.join(missing)}")

    prices = pd.DataFrame(columns)[config.all_tickers()].astype(float)
    prices.index = pd.to_datetime(prices.index)
    prices.index.name = "date"
    return prices.sort_index()
