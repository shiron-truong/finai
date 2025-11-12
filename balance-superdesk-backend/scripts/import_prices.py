import os
import sys
import csv
from datetime import datetime
from pymongo import MongoClient, ASCENDING


def resolve_data_dir() -> str:
    override = os.environ.get("BALANCE_DATA_DIR")
    if override:
        return override
    scripts_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.abspath(os.path.join(scripts_dir, "..", "..", "data-initial"))


def get_mongo_client() -> MongoClient:
    mongo_url = os.environ.get("SUPERDESK_MONGO_URL", "mongodb://localhost:27017/superdesk")
    if "/" not in mongo_url.split("://", 1)[-1]:
        mongo_url += "/superdesk"
    return MongoClient(mongo_url)


def ensure_indexes(db):
    db.prices.create_index([("ticker", ASCENDING), ("ts", ASCENDING)], unique=True)
    db.vnindex.create_index([("ts", ASCENDING)], unique=True)


def parse_ts(s: str) -> datetime:
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except Exception:
        return datetime.utcnow()


def import_prices():
    client = get_mongo_client()
    db = client.get_default_database()
    ensure_indexes(db)

    prices_dir = os.path.join(resolve_data_dir(), "prices")
    if not os.path.isdir(prices_dir):
        print(f"[WARN] Missing directory: {prices_dir}", file=sys.stderr)
        return

    # Import ticker prices: files named <TICKER>.csv with columns: ts, open, high, low, close, volume
    for name in os.listdir(prices_dir):
        if not name.lower().endswith(".csv"):
            continue
        ticker = name.rsplit(".", 1)[0].upper()
        path = os.path.join(prices_dir, name)
        with open(path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    doc = {
                        "ticker": ticker,
                        "ts": parse_ts(row["ts"]),
                        "open": float(row.get("open", 0) or 0),
                        "high": float(row.get("high", 0) or 0),
                        "low": float(row.get("low", 0) or 0),
                        "close": float(row.get("close", 0) or 0),
                        "volume": int(float(row.get("volume", 0) or 0)),
                    }
                    db.prices.update_one(
                        {"ticker": doc["ticker"], "ts": doc["ts"]}, {"$set": doc}, upsert=True
                    )
                except Exception as e:
                    print(f"[WARN] Ticker {ticker} row skipped: {e}", file=sys.stderr)

    # VN-Index file: VNINDEX.csv with columns: ts, value
    vnidx_path = os.path.join(prices_dir, "VNINDEX.csv")
    if os.path.isfile(vnidx_path):
        with open(vnidx_path, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    doc = {
                        "ts": parse_ts(row["ts"]),
                        "value": float(row.get("value", 0) or 0),
                    }
                    db.vnindex.update_one({"ts": doc["ts"]}, {"$set": doc}, upsert=True)
                except Exception as e:
                    print(f"[WARN] VNINDEX row skipped: {e}", file=sys.stderr)

    print("[INFO] Price import complete.")


if __name__ == "__main__":
    import_prices()


