#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_DIR="$ROOT_DIR/backend-api"

if [ ! -f "$BACKEND_DIR/.env" ]; then
  cp "$BACKEND_DIR/.env.example" "$BACKEND_DIR/.env"
  echo "Created backend-api/.env from .env.example"
fi

cd "$BACKEND_DIR"

if command -v uv >/dev/null 2>&1; then
  uv sync
else
  python3 -m venv .venv
  source .venv/bin/activate
  pip install -U pip
  pip install -e .
fi

if [ -d ".venv" ]; then
  source .venv/bin/activate
fi

alembic upgrade head

echo "Database migrations applied successfully."
