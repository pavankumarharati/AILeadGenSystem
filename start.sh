#!/bin/bash
set -e

# Load .env
if [ -f .env ]; then
  set -a && source .env && set +a
fi

# Guard: need real API key
if [[ -z "${GOOGLE_API_KEY:-}" ]]; then
  echo "ERROR: Set GOOGLE_API_KEY in .env first"
  echo "  Get key: https://aistudio.google.com/apikey"
  exit 1
fi

echo "Starting AILeadGenSystem API..."
echo "Docs: http://localhost:8000/docs"
echo "Health: http://localhost:8000/health"
echo ""

.venv/bin/uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
