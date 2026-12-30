#!/usr/bin/env bash
# Run the test suite (no network access needed).
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -d .venv ]; then
    # shellcheck disable=SC1091
    source .venv/bin/activate
fi
python -m pytest -q "$@"