# Analytics methodology

All computations live in `src/analytics/`. They take the price DataFrame produced by
`src/data/loader.py` (one column per ticker, daily close adjusted for splits but not for
dividends) and never download anything.

## Pipeline

1. **Alignment** (`align.py`): only dates where every series has a price are kept.
   Dropped dates are listed in the snapshot and shown as a warning.
2. **Returns** (`returns.py`): simple daily returns, base 100 series and cumulative returns.
3. **Performance** (`performance.py`): total return over the period and excess return
   versus the CAC 40, in percentage points.
4. **Risk** (`risk.py`): annualised volatility (252 trading days), maximum drawdown and
   Sharpe ratio (risk-free rate from `src/config.py`, 0 by default).
5. **Snapshot** (`snapshot.py`): `build_snapshot(prices, start, end)` returns one dict
   used by the dashboard and the terminal summary.

## Formulas

| Indicator | Formula |
| --- | --- |
| Daily return | P(t) / P(t-1) - 1 |
| Base 100 | 100 * P(t) / P(0) |
| Total return (%) | (P(end) / P(start) - 1) * 100 |
| Excess return (pts) | total return of the stock - total return of the CAC 40 |
| Volatility (%) | std(daily returns) * sqrt(252) * 100 |
| Max drawdown (%) | min(P(t) / running max - 1) * 100 |
| Sharpe | (mean daily return * 252 - risk-free rate) / (std * sqrt(252)) |

## Choices and limits

- Missing dates are dropped, never filled, so no price is invented.
- Dividends are not measured: the CAC 40 (^FCHI) is a price index, so price returns are
  compared on both sides.
- Volatility and Sharpe are `None` with fewer than two returns. Sharpe is also `None` when
  volatility is zero (below 1e-12, to absorb rounding). The dashboard shows "n/a".
- Fewer than two common dates raises `NotEnoughDataError`.