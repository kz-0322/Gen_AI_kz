#!/usr/bin/env bash
set -euo pipefail

# Cloud deployment script for Voice-First Multilingual Agricultural Assistant.
# Usage: bash scripts/deploy_cloud.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_ROOT"

if [ ! -f ".env" ]; then
  echo "No .env file found. Copying .env.example to .env..."
  cp .env.example .env
fi

echo "Building and starting production Docker Compose stack..."
docker compose up --build -d

echo "Waiting for API health check at http://localhost:8000/api/v1/health ..."
for attempt in $(seq 1 30); do
  if curl -fsS http://localhost:8000/api/v1/health >/dev/null 2>&1; then
    echo "API is healthy and ready."
    exit 0
  fi
  echo "Waiting for API... (attempt ${attempt}/30)"
  sleep 2
done

echo "ERROR: API failed to become healthy within 60 seconds." >&2
docker compose logs api --tail=50
exit 1
