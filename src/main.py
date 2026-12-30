"""MarketPulse terminal summary: python -m src.main"""

import sys

from src import config
from src.analytics.snapshot import NotEnoughDataError, build_snapshot
from src.data.loader import DataUnavailableError, load_prices


def format_kpi(value, unit):
    """Format a KPI, or return 'n/a' when it is not available."""
    if value is None:
        return "n/a"
    return f"{value:+.2f}{unit}"


def print_summary(snapshot):
    """Print the snapshot as a text table."""
    meta = snapshot["meta"]
    print("=== MarketPulse - The Lebanese ===")
    print(f"Source  : {meta['source']}")
    print(f"Period  : {meta['start']} -> {meta['end']} ({meta['frequency']})")
    print(f"Sessions: {meta['common_dates']} common dates")
    print()
    print(f"{'Asset':<22}{'Period return':>14}{'vs index':>14}")
    for asset in config.all_assets():
        kpis = snapshot["kpis"][asset["ticker"]]
        total = format_kpi(kpis.get("total_return_pct"), " %")
        excess = format_kpi(kpis.get("excess_vs_benchmark_pts"), " pts")
        print(f"{asset['name']:<22}{total:>14}{excess:>14}")
    for warning in snapshot["warnings"]:
        print(f"Warning: {warning}")


def main():
    try:
        prices = load_prices(config.DATA_SOURCE)
        if (prices <= 0).any().any() or prices.isin([float("inf")]).any().any():
            raise DataUnavailableError("the source returned invalid prices.")
        snapshot = build_snapshot(prices)
    except (DataUnavailableError, NotEnoughDataError) as error:
        print(f"Data unavailable ({config.DATA_SOURCE}): {error}")
        print("Tip: MARKETPULSE_SOURCE=sample python -m src.main")
        return 1
    print_summary(snapshot)
    return 0


if __name__ == "__main__":
    sys.exit(main())
