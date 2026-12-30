#!/usr/bin/env bash
# Check code style, same as the CI.
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -d .venv ]; then
    # shellcheck disable=SC1091
    source .venv/bin/activate
fi
ruff check .
ruff format --check .