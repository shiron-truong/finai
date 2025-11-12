#!/usr/bin/env bash
set -euo pipefail

echo "==== Balance 2025 - 1 Click Start (macOS/Linux) ===="

if ! command -v docker >/dev/null 2>&1; then
  echo "[ERROR] Docker is not installed or not in PATH. Please install Docker Desktop / Docker Engine."
  exit 1
fi

# Ensure Docker is running
if ! docker info >/dev/null 2>&1; then
  echo "[ERROR] Docker is not running. Please start Docker Desktop / Docker daemon."
  exit 1
fi

pushd balance-superdesk-backend >/dev/null
echo "[INFO] Starting backend containers..."
docker compose pull
docker compose up -d mongo redis elasticsearch superdesk-server superdesk-client
popd >/dev/null

echo "[INFO] Running first-time import if database is empty..."
bash tools/run_first_time_import.sh || true

echo "[INFO] Building and starting frontend container..."
docker compose -f balance-superdesk-backend/docker-compose.yml up -d --build balance-frontend

echo "[INFO] Opening browser tabs..."
if command -v xdg-open >/dev/null 2>&1; then
  xdg-open "http://localhost:3000" >/dev/null 2>&1 || true
  xdg-open "http://localhost:8080" >/dev/null 2>&1 || true
elif command -v open >/dev/null 2>&1; then
  open "http://localhost:3000"
  open "http://localhost:8080"
fi

echo "==== Balance 2025 - Started ===="


