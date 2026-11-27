#!/usr/bin/env bash
# Run the Hawk demo server
# Usage: ./run.sh

set -e

cd "$(dirname "$0")"

# Install Python dependencies if needed
if ! python -c "import fastapi" 2>/dev/null; then
  echo "Installing Python dependencies..."
  pip install -r requirements.txt
fi

echo "Starting Hawk server at http://localhost:8000"
PYTHONPATH="$(pwd)/src" uvicorn server:app --reload
