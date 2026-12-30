# Project scope - MarketPulse The Lebanese

Status: final version, 2026-12-30. Scope and tickers chosen by the team.
## 1. Team

- Hugo Clauzon (@HugoYahh), lead: foundations, CI, integration
- Rudy (@rudyyj): data
- Mathis (@Mathis2103): analytics
- Enrique (@Enrique-JaraRon): dashboard

Repository: https://github.com/HugoYahh/esilv-marketpulse-if3-t10

## 2. Financial question

Over the last 12 months, did an energy stock (TotalEnergies) and a luxury
stock (LVMH) outperform or underperform the CAC 40, and with what risk?
Target audience: a retail investor comparing two very different sectors of
the French market against their common benchmark.

## 3. Universe

- Benchmark: CAC 40, Yahoo `^FCHI`, Bloomberg `CAC Index`
- Instrument A: TotalEnergies SE, Yahoo `TTE.PA`, Bloomberg `TTE FP Equity`
- Instrument B: LVMH, Yahoo `MC.PA`, Bloomberg `MC FP Equity`

Both stocks are CAC 40 constituents. All three series are quoted in EUR on
Euronext Paris.

Same exchange and same currency: no FX conversion, same trading calendar.

## 4. Data

- Source: Yahoo Finance through yfinance. Offline sample dataset in
  `data/sample/` for tests and as a fallback, always labelled SAMPLE.
- Bloomberg: provider written in APPROVED_SAMPLE mode, no LIVE connection.
- Period: rolling 1 year. Frequency: daily.
- Field: daily close, adjusted for splits but not for dividends, for all
  three series. The CAC 40 (^FCHI) is a price index that excludes dividends,
  so price returns are compared on both sides. Dividends are not measured.
- Non-trading days and missing dates: only dates common to the 3 series are
  kept (no interpolation). Dropped dates are counted and displayed.

## 5. Module contracts

### Data -> Analytics

`src/data/loader.py`: `load_prices(source: str) -> pandas.DataFrame`

- `source` is `"yahoo"`, `"sample"` or `"bloomberg"`.
- Index: `date` (sorted DatetimeIndex, no duplicates).
- Columns: `FCHI`, `TTE`, `MC` (canonical tickers from `src/config.py`).
- Values: close (excluding dividends) as float, NaN when missing.
- On failure: `DataUnavailableError` (importable from `src/data/loader.py`).

### Analytics -> App

`src/analytics/snapshot.py`: `build_snapshot(prices, start=None, end=None) -> dict`

- `meta`: `source`, `start`, `end`, `frequency`, `common_dates`, `dropped_dates`.
- `base100`: DataFrame of the 3 series rebased to 100.
- `cumulative`: DataFrame of cumulative returns in %.
- `kpis`: dict per ticker (`total_return_pct`, `excess_vs_benchmark_pts`,
  `volatility_pct`, `max_drawdown_pct`, `sharpe`), `None` when not available.
- `warnings`: list of messages to display.

### App

`src/app/dashboard.py` exposes `app` (Dash object) and `main()`, which starts the server.
The app performs no financial computation.

## 6. KPIs and dashboard

KPIs: total return, excess return vs CAC 40 in points; optional: annualised
volatility, maximum drawdown, Sharpe ratio (risk-free rate = 0, documented assumption).

Page: header (index, 2 instruments, source, period, frequency), base-100
chart of the 3 series, KPI cards, period selector (1M, 3M, 6M, 1Y) and
metric selector, warning area for incomplete data, auto refresh.

## 7. Backlog

Issues: https://github.com/HugoYahh/esilv-marketpulse-if3-t10/issues

Each issue states goal, acceptance criteria, developer and reviewer.

## 8. Run, test, risks

- Run: `./scripts/run.sh`
- Tests: `./scripts/test.sh`
- Lint: `./scripts/lint.sh`

Risks: Yahoo unavailable or rate-limited (fallback to SAMPLE); yfinance
API changes; public holidays.

Out of scope: deployment, LIVE Bloomberg, containers.
