from src import config

MAX_GAP_DAYS = 5


def check_prices(prices):
    """Return a list of warnings about the quality of the prices."""
    if prices.empty:
        return ["No price data."]

    warnings = []
    missing_columns = [t for t in config.all_tickers() if t not in prices.columns]
    if missing_columns:
        warnings.append(f"Missing series: {', '.join(missing_columns)}.")

    duplicates = int(prices.index.duplicated().sum())
    if duplicates:
        warnings.append(f"{duplicates} duplicated date(s).")

    for ticker in prices.columns:
        series = prices[ticker]
        missing = int(series.isna().sum())
        if missing:
            warnings.append(f"{ticker}: {missing} missing value(s).")
        if (series.dropna() <= 0).any():
            warnings.append(f"{ticker}: zero or negative prices.")

    # Sort the dates for the gap check without modifying the original data.
    gaps = prices.index.sort_values().to_series().diff().dt.days
    long_gaps = int((gaps > MAX_GAP_DAYS).sum())
    if long_gaps:
        warnings.append(f"{long_gaps} gap(s) longer than {MAX_GAP_DAYS} days between dates.")

    return warnings
