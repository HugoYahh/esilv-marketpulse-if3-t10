"""Builds the snapshot consumed by the dashboard and the terminal summary."""

from src import config
from src.analytics.align import align_prices
from src.analytics.performance import excess_return_pts, total_return_pct
from src.analytics.returns import cumulative_returns_pct, daily_returns, rebase_100
from src.analytics.risk import annualized_volatility_pct, max_drawdown_pct, sharpe_ratio


class NotEnoughDataError(ValueError):
    """Raised when fewer than two common dates remain."""


def build_snapshot(prices, start=None, end=None):
    """Return the snapshot dict described in docs/PROJECT_SCOPE.md."""
    window = prices.loc[start:end]
    aligned, dropped = align_prices(window)
    if len(aligned) < 2:
        raise NotEnoughDataError("Fewer than two dates are common to all series.")

    warnings = []
    if dropped:
        warnings.append(f"{len(dropped)} date(s) dropped because at least one series had no price.")

    benchmark = config.BENCHMARK["ticker"]
    benchmark_return = total_return_pct(aligned[benchmark])
    returns = daily_returns(aligned)

    kpis = {}
    for ticker in aligned.columns:
        total = total_return_pct(aligned[ticker])
        kpis[ticker] = {
            "total_return_pct": float(total),
            "excess_vs_benchmark_pts": (
                None if ticker == benchmark else float(excess_return_pts(total, benchmark_return))
            ),
            "volatility_pct": annualized_volatility_pct(returns[ticker]),
            "max_drawdown_pct": max_drawdown_pct(aligned[ticker]),
            "sharpe": sharpe_ratio(returns[ticker]),
        }

    return {
        "meta": {
            "source": prices.attrs.get("source", "unknown"),
            "start": aligned.index[0].date().isoformat(),
            "end": aligned.index[-1].date().isoformat(),
            "frequency": "daily",
            "common_dates": len(aligned),
            "dropped_dates": [d.date().isoformat() for d in dropped],
        },
        "base100": rebase_100(aligned),
        "cumulative": cumulative_returns_pct(aligned),
        "kpis": kpis,
        "warnings": warnings,
    }
