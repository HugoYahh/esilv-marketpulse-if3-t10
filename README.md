# MarketPulse - The Lebanese

![CI](https://github.com/HugoYahh/esilv-marketpulse-if3-t10/actions/workflows/ci.yml/badge.svg)

Python + Dash application that compares two CAC 40 stocks with their benchmark
index over one year, on common trading days.

- Benchmark: CAC 40 (`^FCHI`)
- Instrument A: TotalEnergies SE (`TTE.PA`)
- Instrument B: LVMH (`MC.PA`)

All three are quoted in EUR on Euronext Paris.

Documentation:

- [Project scope](docs/PROJECT_SCOPE.md)
- [Analytics methodology](docs/ANALYTICS.md)
- [Dashboard guide](docs/DASHBOARD.md)

## Requirements

- Python 3.11 or later
- Linux, macOS or GitHub Codespaces
- Internet access for live Yahoo Finance data (not needed in sample mode)

## Quick start

```bash
git clone https://github.com/HugoYahh/esilv-marketpulse-if3-t10.git
cd esilv-marketpulse-if3-t10
./scripts/run.sh
```

The script creates a virtual environment in `.venv`, installs the dependencies
and starts the dashboard on http://127.0.0.1:8050.

## Usage

Dashboard with live Yahoo Finance data:

```bash
./scripts/run.sh
```

Summary in the terminal:

```bash
./scripts/run.sh cli
```

To work offline, choose another data source, `sample` or `bloomberg`:

```bash
MARKETPULSE_SOURCE=sample ./scripts/run.sh
```

Tests and code style:

```bash
./scripts/test.sh
./scripts/lint.sh
```

## Data

- Source: Yahoo Finance through `yfinance`, daily close over the last year,
  adjusted for splits but not for dividends.
- Only dates common to the three series are kept, with no interpolation.
  Dropped dates are reported in the dashboard.
- `data/sample/prices_sample.csv` is an offline snapshot of Yahoo prices. The
  dashboard falls back to it, with a visible warning, when Yahoo is unavailable.
- `data/sample/bloomberg_sample.json` is a five-day teaching sample
  (APPROVED_SAMPLE mode). There is no live Bloomberg connection.

## Architecture

- `src/config.py`: tickers and settings
- `src/main.py`: terminal summary
- `src/data/`: data sources and quality checks
- `src/analytics/`: alignment, returns, base 100 and KPIs
- `src/app/`: Dash dashboard, display only
- `tests/`: pytest suite, no network
- `scripts/`: run, test and lint scripts

Flow: `config -> data -> analytics -> app`. The dashboard performs no financial
computation.

## Quality

Every pull request runs `ruff check`, `ruff format --check` and `pytest` in
GitHub Actions. Versions are tagged with the manual Release workflow.

## Limitations

- Live data depends on Yahoo Finance availability and rate limits.
- Returns are price returns: dividends are excluded for the stocks and the index.
- The Sharpe ratio assumes a risk-free rate of 0.
- The app runs locally on a development server. It is not deployed.

## Team

See [TEAM.md](TEAM.md) and [CONTRIBUTING.md](CONTRIBUTING.md).
