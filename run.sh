#!/usr/bin/env bash
# Starts the API on http://localhost:8000 and reloads on changes.
# Every other task is in the Makefile: run `make` to list them.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"

make --silent setup
exec .venv/bin/uvicorn backend.main:app --reload --reload-dir backend --port 8000 "$@"
