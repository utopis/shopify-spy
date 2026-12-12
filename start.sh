#!/usr/bin/env bash
set -euo pipefail

echo "🚀 Starting AI Commerce Store Spy (Free Koala Inspector / PPSPY Alternative)..."

if command -v uv >/dev/null 2>&1; then
  uv run python web_ui.py
  exit 0
fi

if [ ! -d .venv ]; then
  echo "⚙️  Creating Python virtual environment and installing shopify-spy..."
  python3 -m venv .venv
  .venv/bin/pip install --upgrade pip >/dev/null
  .venv/bin/pip install -e .
fi

.venv/bin/python web_ui.py
