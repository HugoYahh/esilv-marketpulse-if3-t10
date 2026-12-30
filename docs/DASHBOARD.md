# Dashboard

## Start the app

From the repository root, install the dependencies and start the dashboard:

```bash
pip install -r requirements.txt
python -m src.app.dashboard
```

Open http://127.0.0.1:8050 in your browser. The default source is Yahoo Finance.

For a demo without internet, use:

```bash
MARKETPULSE_SOURCE=sample python -m src.app.dashboard
```

The Bloomberg approved sample can also be selected with `MARKETPULSE_SOURCE=bloomberg`. Once the launch scripts are available, `./scripts/run.sh` can be used to start the app too.

![Dashboard running in SAMPLE mode](img/dashboard.png)

## Read the dashboard

- The header shows the two stocks, TotalEnergies and LVMH, and their benchmark, the CAC 40.
- The data line shows the source, the actual date range, the daily frequency and the number of dates shared by all three series.
- The period control (1M, 3M, 6M or 1Y) selects a window going back from the last available date.
- The metric control switches the chart between base 100 (starting at 100) and cumulative return (starting at 0%).
- The chart compares the three series over the same dates. The dotted line is the CAC 40.
- The three KPI cards show the results for the selected period.

## KPIs

| KPI | Meaning |
| --- | --- |
| Period return | Price change over the period, in %. Dividends are excluded. |
| vs CAC 40 | Difference between the stock return and the benchmark return, in percentage points. |
| Volatility (annual) | Annualized volatility of daily returns, in %. |
| Max drawdown | Largest fall from a previous peak during the period, in %. |
| Sharpe ratio | Annualized risk-adjusted return, with a risk-free rate of 0. |

A value of `n/a` means the KPI cannot be calculated or does not apply (for example, the benchmark's return relative to itself).

## Sources and refresh

- Yahoo Finance (live): prices from Yahoo Finance.
- SAMPLE: local offline snapshot, not live data.
- Bloomberg APPROVED_SAMPLE: approved sample, not live data.

The page requests an update every 15 minutes. Prices are cached for 15 minutes to avoid repeated downloads when changing the controls. If the refresh runs just before the cache expires, a new download may only happen at the next refresh (up to about 30 minutes between downloads). The sample data will not change unless the local file is updated.

## Data warnings

| Situation | What the app shows |
| --- | --- |
| Live data unavailable | Falls back to the offline SAMPLE with a warning. |
| Missing prices or long gaps | Shows warnings. The chart and KPIs use common dates only. |
| No data, missing series or invalid prices | Shows "No data to display." and the reason. The chart and cards are cleared. |
| Fewer than two common dates | Shows "No data to display." and explains why. |

Always check the source and warnings before interpreting the results.
