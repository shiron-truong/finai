import json
import os
import sys
import re
from datetime import datetime
from html import unescape

from pymongo import MongoClient, ASCENDING

try:
    import requests  # type: ignore
except Exception:  # pragma: no cover
    requests = None

TAG_RE = re.compile(r"<[^>]+>")


def strip_tags(value: str) -> str:
    return unescape(TAG_RE.sub(" ", value or "")).strip()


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
    db.articles.create_index([("url", ASCENDING)], unique=True)
    db.articles.create_index([("published_at", ASCENDING)])
    db.articles.create_index([("tickers", ASCENDING)])
    db.articles.create_index([("categories", ASCENDING)])


class ElasticsearchIndexer:
    def __init__(self):
        self.enabled = os.environ.get("INDEX_ELASTICSEARCH", "true").lower() != "false" and requests is not None
        self.base_url = os.environ.get("ELASTICSEARCH_URL", "http://localhost:9200")
        self.index = os.environ.get("BALANCE_ES_INDEX", "balance_articles")
        self.session = requests.Session() if self.enabled else None
        self.buffer = []
        self.batch_size = 500
        if self.enabled:
            self.ensure_index()

    def ensure_index(self):
        if not self.enabled or not self.session:
            return
        resp = self.session.get(f"{self.base_url}/{self.index}")
        if resp.status_code == 404:
            mapping = {
                "settings": {
                    "number_of_shards": 1,
                    "analysis": {
                        "analyzer": {
                            "vi_analyzer": {
                                "type": "custom",
                                "tokenizer": "standard",
                                "filter": ["lowercase", "asciifolding"]
                            }
                        }
                    }
                },
                "mappings": {
                    "properties": {
                        "title": {"type": "text", "analyzer": "vi_analyzer"},
                        "summary": {"type": "text", "analyzer": "vi_analyzer"},
                        "body": {"type": "text", "analyzer": "vi_analyzer"},
                        "source": {"type": "keyword"},
                        "categories": {"type": "keyword"},
                        "published_at": {"type": "date"}
                    }
                }
            }
            create = self.session.put(f"{self.base_url}/{self.index}", json=mapping)
            create.raise_for_status()

    def add(self, doc_id: str, body: dict):
        if not self.enabled or not self.session:
            return
        action = {"index": {"_index": self.index, "_id": doc_id}}
        self.buffer.append(json.dumps(action))
        self.buffer.append(json.dumps(body, ensure_ascii=False))
        if len(self.buffer) >= self.batch_size * 2:
            self.flush()

    def flush(self):
        if not self.enabled or not self.buffer or not self.session:
            return
        payload = "\n".join(self.buffer) + "\n"
        resp = self.session.post(
            f"{self.base_url}/_bulk", data=payload.encode("utf-8"), headers={"Content-Type": "application/x-ndjson"}
        )
        resp.raise_for_status()
        self.buffer = []

    def finalize(self):
        self.flush()


def load_jsonl(path):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def import_articles():
    client = get_mongo_client()
    db = client.get_default_database()
    ensure_indexes(db)
    indexer = ElasticsearchIndexer()

    base_dir = os.path.join(resolve_data_dir(), "articles")
    if not os.path.isdir(base_dir):
        print(f"[WARN] Missing directory: {base_dir}", file=sys.stderr)
        return

    total = 0
    for name in os.listdir(base_dir):
        if not name.endswith(".jsonl"):
            continue
        path = os.path.join(base_dir, name)
        for doc in load_jsonl(path):
            doc.setdefault("source", "unknown")
            if "published_at" in doc and isinstance(doc["published_at"], str):
                try:
                    doc["published_at"] = datetime.fromisoformat(doc["published_at"].replace("Z", "+00:00"))
                except Exception:
                    pass
            try:
                db.articles.update_one({"url": doc.get("url")}, {"$setOnInsert": doc}, upsert=True)
                total += 1
            except Exception as e:
                print(f"[WARN] Skipped doc due to error: {e}", file=sys.stderr)
            else:
                body_text = strip_tags(doc.get("body_html", ""))
                doc_id = doc.get("url") or str(doc.get("_id") or "")
                if not doc_id:
                    continue
                indexer.add(
                    doc_id,
                    {
                        "title": doc.get("title"),
                        "summary": doc.get("summary"),
                        "body": body_text,
                        "source": doc.get("source"),
                        "categories": doc.get("categories"),
                        "published_at": doc.get("published_at").isoformat()
                        if isinstance(doc.get("published_at"), datetime)
                        else doc.get("published_at"),
                        "url": doc.get("url")
                    },
                )
    indexer.finalize()
    print(f"[INFO] Imported/Upserted articles: {total}")


if __name__ == "__main__":
    import_articles()


