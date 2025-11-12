import os
import json
import time
import re
import hashlib
from datetime import datetime, timedelta
from typing import Iterable, List, Dict, Set, Optional

import requests
from bs4 import BeautifulSoup
from urllib3.util.retry import Retry
from requests.adapters import HTTPAdapter

DATA_ROOT = os.environ.get(
    "BALANCE_DATA_DIR",
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "data-initial")),
)
OUT_DIR = os.path.join(DATA_ROOT, "articles")
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PATH = os.path.join(OUT_DIR, "vietstock.jsonl")

HEADERS = {
    "User-Agent": "BalanceBot/1.0 (+https://balance.vn) respect-robots"
}

CATEGORY_SEEDS = [
    {
        "slug": "chung-khoan",
        "category": "Markets",
        "url": "https://vietstock.vn/chung-khoan.htm",
    },
    {
        "slug": "doanh-nghiep",
        "category": "Companies",
        "url": "https://vietstock.vn/doanh-nghiep.htm",
    },
    {
        "slug": "vi-mo",
        "category": "Policy",
        "url": "https://vietstock.vn/vi-mo.htm",
    },
    {
        "slug": "hang-hoa",
        "category": "Commodities",
        "url": "https://vietstock.vn/hang-hoa.htm",
    },
]

TICKER_PATTERN = re.compile(r"\b[A-Z]{3,5}\d?\b")


class ArticleStore:
    def __init__(self, path: str):
        self.path = path
        self.seen_hashes: Set[str] = set()
        self._load_existing()

    def _load_existing(self):
        if not os.path.isfile(self.path):
            return
        with open(self.path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    doc = json.loads(line)
                    doc_hash = doc.get("doc_hash")
                    if doc_hash:
                        self.seen_hashes.add(doc_hash)
                except json.JSONDecodeError:
                    continue

    def append(self, doc: Dict):
        doc_hash = doc.get("doc_hash")
        if doc_hash and doc_hash in self.seen_hashes:
            return False
        if doc_hash:
            self.seen_hashes.add(doc_hash)
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(doc, ensure_ascii=False) + "\n")
        return True


def build_session() -> requests.Session:
    session = requests.Session()
    retry = Retry(
        total=5,
        backoff_factor=0.5,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    session.headers.update(HEADERS)
    return session


def absolute_url(href: str) -> Optional[str]:
    if not href:
        return None
    if href.startswith("http"):
        return href
    if not href.startswith("/"):
        href = "/" + href
    return f"https://vietstock.vn{href}"


def parse_published_at(soup: BeautifulSoup) -> Optional[str]:
    meta = soup.find("meta", {"property": "article:published_time"})
    if meta and meta.get("content"):
        return meta["content"]
    node = soup.find("time")
    if node and node.get("datetime"):
        return node["datetime"]
    if node:
        text = node.get_text(strip=True)
        for fmt in ("%H:%M | %d/%m/%Y", "%d/%m/%Y %H:%M"):
            try:
                return datetime.strptime(text, fmt).isoformat()
            except Exception:
                continue
    span = soup.find("span", {"class": "time"})
    if span:
        text = span.get_text(strip=True)
        for fmt in ("%H:%M | %d/%m/%Y", "%d/%m/%Y %H:%M"):
            try:
                return datetime.strptime(text, fmt).isoformat()
            except Exception:
                continue
    return None


def extract_body_html(soup: BeautifulSoup) -> str:
    candidates = [
        ("div", {"class": "article-content"}),
        ("div", {"id": "contentdetail"}),
        ("div", {"class": "article-body"}),
        ("div", {"class": "content"}),  # fallback
    ]
    for name, attrs in candidates:
        node = soup.find(name, attrs=attrs)
        if node:
            return str(node)
    article = soup.find("article")
    return str(article) if article else ""


def extract_summary(soup: BeautifulSoup) -> str:
    candidates = [
        ("div", {"class": "sapo"}),
        ("p", {"class": "sapo"}),
        ("h2", {"class": "sapo"}),
    ]
    for name, attrs in candidates:
        node = soup.find(name, attrs=attrs)
        if node:
            return node.get_text(strip=True)
    return ""


def extract_images(soup: BeautifulSoup) -> List[str]:
    urls = []
    for img in soup.select("img"):
        src = img.get("data-src") or img.get("src")
        if not src or src.startswith("data:"):
            continue
        urls.append(src)
    return urls[:10]


def extract_tickers(text: str) -> List[str]:
    tickers = set()
    for match in TICKER_PATTERN.findall(text):
        if len(match) >= 3:
            tickers.add(match)
    return sorted(tickers)


def normalize_article(url: str, html: str, category: str) -> Dict:
    soup = BeautifulSoup(html, "html.parser")
    title_node = soup.find("h1")
    title = title_node.get_text(strip=True) if title_node else ""
    body_html = extract_body_html(soup)
    plain_text = BeautifulSoup(body_html, "html.parser").get_text(" ", strip=True)
    summary = extract_summary(soup)
    published = parse_published_at(soup)

    doc_hash = hashlib.sha256((url + body_html).encode("utf-8")).hexdigest()
    return {
        "title": title,
        "body_html": body_html,
        "summary": summary,
        "published_at": published or datetime.utcnow().isoformat(),
        "source": "Vietstock",
        "url": url,
        "tickers": extract_tickers(plain_text),
        "categories": [category],
        "authors": [],
        "images": extract_images(soup),
        "doc_hash": doc_hash,
    }


def extract_links_from_list(html: str) -> Iterable[str]:
    soup = BeautifulSoup(html, "html.parser")
    for selector in [
        "div.list-news a",
        "ul.list-news a",
        "h3 a",
        "article h3 a",
    ]:
        for a in soup.select(selector):
            href = a.get("href")
            if not href:
                continue
            abs_url = absolute_url(href)
            if abs_url and abs_url.endswith(".htm"):
                yield abs_url


def scrape_category(session: requests.Session, slug: str, url: str, category: str, days_back: int, pages: int, store: ArticleStore):
    cutoff = datetime.utcnow() - timedelta(days=days_back)
    seen_urls: Set[str] = set()
    total = 0

    for page in range(1, pages + 1):
        list_url = url if page == 1 else f"{url}?page={page}"
        try:
            resp = session.get(list_url, timeout=15)
            resp.raise_for_status()
        except requests.RequestException:
            continue
        for article_url in extract_links_from_list(resp.text):
            if article_url in seen_urls:
                continue
            seen_urls.add(article_url)
            try:
                detail = session.get(article_url, timeout=15)
                detail.raise_for_status()
            except requests.RequestException:
                continue
            doc = normalize_article(article_url, detail.text, category)
            try:
                published_dt = datetime.fromisoformat(doc["published_at"].replace("Z", "+00:00"))
            except Exception:
                published_dt = datetime.utcnow()
            if published_dt < cutoff:
                return total
            if store.append(doc):
                total += 1
            time.sleep(0.2)
    return total


def scrape_vietstock(days_back: int = 30, per_category_pages: int = 10):
    session = build_session()
    store = ArticleStore(OUT_PATH)
    total = 0
    for seed in CATEGORY_SEEDS:
        total += scrape_category(
            session,
            slug=seed["slug"],
            url=seed["url"],
            category=seed["category"],
            days_back=days_back,
            pages=per_category_pages,
            store=store,
        )
    print(f"[Vietstock] Upserted {total} new articles -> {OUT_PATH}")


if __name__ == "__main__":
    scrape_vietstock(days_back=120, per_category_pages=40)


