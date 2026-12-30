#!/usr/bin/env bash
# Run MarketPulse from a clean clone.
# Usage: ./scripts/run.sh        -> dashboard on http://127.0.0.1:8050
#        ./scripts/run.sh cli    -> terminal summary
set -euo pipefail

cd "$(dirname "$0")/.."

if [ ! -d .venv ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
python -m pip install --quiet -r requirements.txt

if [ "${1:-app}" = "cli" ]; then
    python -m src.main
else
    python -m src.app.dashboard
fi