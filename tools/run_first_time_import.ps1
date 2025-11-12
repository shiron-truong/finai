param()

Write-Host "[INFO] Checking if Mongo has content..."
$composeFile = "balance-superdesk-backend/docker-compose.yml"
$mongoContainer = docker compose -f $composeFile ps -q mongo

if (-not $mongoContainer) {
  Write-Host "[WARN] Mongo container not found; treating as empty."
  $count = 0
} else {
  $count = docker exec $mongoContainer mongosh --quiet "mongodb://localhost:27017/superdesk" --eval "db.getCollection('articles').count()" 2>$null
  if ($LASTEXITCODE -eq 0 -and [int]$count -gt 0) {
    Write-Host "[INFO] Database already has documents ($count). Skipping first-time import."
    exit 0
  }
}

Write-Host "[INFO] Running scrapers (CafeF, Vietstock)..."
python tools/scrapers/cafef_scraper/main.py 2>$null
python tools/scrapers/vietstock_scraper/main.py 2>$null

Write-Host "[INFO] Fetching HOSE prices + VN-Index..."
python tools/ingestors/prices_fetcher/fetch_prices.py 2>$null

Write-Host "[INFO] Ensuring admin user exists..."
docker compose -f $composeFile exec -T superdesk-server python /opt/balance/scripts/seed_admin.py

Write-Host "[INFO] Importing articles and prices into Mongo..."
docker compose -f $composeFile exec -T superdesk-server python /opt/balance/scripts/import_articles.py
docker compose -f $composeFile exec -T superdesk-server python /opt/balance/scripts/import_prices.py

Write-Host "[INFO] First-time import complete."


