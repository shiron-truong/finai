#!/usr/bin/env bash
set -euo pipefail

COMPOSE_FILE="balance-superdesk-backend/docker-compose.yml"
COMPOSE="docker compose -f ${COMPOSE_FILE}"

echo "[INFO] Checking if Mongo has content..."
MONGO_CONTAINER=$($COMPOSE ps -q mongo)
if [ -z "$MONGO_CONTAINER" ]; then
  echo "[WARN] Mongo container not detected yet."
  DOC_COUNT=0
else
  DOC_COUNT=$(docker exec "$MONGO_CONTAINER" mongosh --quiet "mongodb://localhost:27017/superdesk" --eval "db.getCollection('articles').count()" 2>/dev/null || echo "0")
fi

if [ "${DOC_COUNT:-0}" -gt 0 ]; then
  echo "[INFO] Database already has documents ($DOC_COUNT). Skipping first-time import."
  exit 0
fi

echo "[INFO] Running scrapers (CafeF, Vietstock)..."
python3 tools/scrapers/cafef_scraper/main.py || true
python3 tools/scrapers/vietstock_scraper/main.py || true

echo "[INFO] Fetching HOSE prices + VN-Index..."
python3 tools/ingestors/prices_fetcher/fetch_prices.py || true

echo "[INFO] Ensuring admin user exists..."
$COMPOSE exec -T superdesk-server python /opt/balance/scripts/seed_admin.py

echo "[INFO] Importing articles and prices into Mongo..."
$COMPOSE exec -T superdesk-server python /opt/balance/scripts/import_articles.py
$COMPOSE exec -T superdesk-server python /opt/balance/scripts/import_prices.py

echo "[INFO] First-time import complete."


