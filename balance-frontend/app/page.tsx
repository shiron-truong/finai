"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import useSWR from "swr";
import clsx from "clsx";
import { MagnifyingGlassIcon } from "@heroicons/react/24/solid";

type Article = {
  id?: string;
  title: string;
  summary?: string;
  source?: string;
  url?: string;
  image?: string;
  category?: string;
  publishedAt?: string;
};

type MarketTicker = {
  ticker: string;
  lastClose: number;
  change: number;
  changePct: number;
  volume: number;
  ts?: string;
};

type MarketSnapshot = {
  tickers: MarketTicker[];
  vnindex: {
    value: number;
    change: number;
    changePct: number;
    ts?: string;
  } | null;
};

const fetcher = (url: string) => fetch(url).then((res) => res.json());

const categories = [
  { id: "all", label: "Tất cả" },
  { id: "Markets", label: "Thị trường" },
  { id: "Companies", label: "Doanh nghiệp" },
  { id: "Policy", label: "Chính sách" },
  { id: "Commodities", label: "Hàng hoá" }
];

function useInfiniteArticles(search: string, category: string) {
  const [page, setPage] = useState(1);
  const [articles, setArticles] = useState<Article[]>([]);
  const [hasMore, setHasMore] = useState(true);

  const { data, isLoading } = useSWR(
    `/api/articles?page=${page}&pageSize=20&q=${encodeURIComponent(search)}&category=${category}`,
    fetcher,
    { keepPreviousData: true }
  );

  useEffect(() => {
    setArticles([]);
    setPage(1);
    setHasMore(true);
  }, [search, category]);

  useEffect(() => {
    if (!data) return;
    if (page === 1) {
      setArticles(data.data);
    } else {
      setArticles((prev) => [...prev, ...data.data]);
    }
    setHasMore(data.pagination?.hasMore ?? false);
  }, [data, page]);

  const loadMore = useCallback(() => {
    if (!hasMore) return;
    setPage((p) => p + 1);
  }, [hasMore]);

  return { articles, isLoading, loadMore, hasMore, page };
}

function formatPublished(publishedAt?: string) {
  if (!publishedAt) return "";
  const date = new Date(publishedAt);
  return date.toLocaleString("vi-VN", { hour12: false });
}

function TickerRow({ ticker }: { ticker: MarketTicker }) {
  const isUp = ticker.change >= 0;
  return (
    <div
      style={{
        display: "flex",
        justifyContent: "space-between",
        padding: "10px 0",
        borderBottom: "1px solid rgba(255,255,255,0.06)"
      }}
    >
      <div>
        <div style={{ fontWeight: 600 }}>{ticker.ticker}</div>
        <div style={{ fontSize: 12, opacity: 0.6 }}>{ticker.volume.toLocaleString("vi-VN")} cp</div>
      </div>
      <div style={{ textAlign: "right" }}>
        <div>{ticker.lastClose.toFixed(2)}</div>
        <div className={isUp ? "ticker-green" : "ticker-red"}>
          {isUp ? "+" : ""}
          {ticker.change.toFixed(2)} ({isUp ? "+" : ""}
          {ticker.changePct.toFixed(2)}%)
        </div>
      </div>
    </div>
  );
}

function MarketsPanel() {
  const snapshot = useMarketsStream();
  const vn = snapshot?.vnindex;
  const tickers: MarketTicker[] = snapshot?.tickers ?? [];

  return (
    <div className="card scrollable">
      <h3 style={{ marginTop: 0, marginBottom: 8, fontSize: 18 }}>VN-Index</h3>
      {vn ? (
        <div style={{ marginBottom: 16 }}>
          <div style={{ fontSize: 34, fontWeight: 700 }}>{vn.value.toFixed(2)}</div>
          <div className={vn.change >= 0 ? "ticker-green" : "ticker-red"} style={{ fontSize: 14 }}>
            {vn.change >= 0 ? "+" : ""}
            {vn.change.toFixed(2)} ({vn.changePct >= 0 ? "+" : ""}
            {vn.changePct.toFixed(2)}%)
          </div>
          <div style={{ fontSize: 12, opacity: 0.6 }}>{vn.ts ? formatPublished(vn.ts) : ""}</div>
        </div>
      ) : (
        <div>Đang tải dữ liệu VN-Index...</div>
      )}

      <h4 style={{ marginTop: 16, marginBottom: 12 }}>Top giao dịch HOSE</h4>
      <div>
        {tickers.slice(0, 25).map((item) => (
          <TickerRow key={item.ticker} ticker={item} />
        ))}
      </div>
    </div>
  );
}

function VideoPanel() {
  return (
    <div className="card">
      <h3 style={{ marginTop: 0, marginBottom: 12, fontSize: 18 }}>Balance TV</h3>
      <div
        style={{
          background: "linear-gradient(135deg, rgba(65,65,65,0.6), rgba(25,25,25,0.9))",
          borderRadius: 12,
          padding: 16,
          minHeight: 180,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between"
        }}
      >
        <div>
          <div style={{ fontSize: 12, opacity: 0.7 }}>In Focus</div>
          <div style={{ fontSize: 20, fontWeight: 600, marginTop: 4 }}>VN Market Pulse</div>
          <p style={{ opacity: 0.7 }}>
            Video cập nhật thị trường hàng ngày, dữ liệu realtime từ Balance Analytics.
          </p>
        </div>
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            fontSize: 14,
            opacity: 0.8
          }}
        >
          <span>Phát 24/7</span>
          <span>▶</span>
        </div>
      </div>
    </div>
  );
}

function FeaturedInFocus({ articles }: { articles: Article[] }) {
  return (
    <div className="card">
      <div style={{ fontSize: 13, letterSpacing: 1.2, opacity: 0.6, marginBottom: 12 }}>IN FOCUS</div>
      {articles.map((article) => (
        <a href={article.url} key={article.id ?? article.url} target="_blank" rel="noreferrer">
          <article style={{ marginBottom: 18 }}>
            {article.image && (
              <div
                style={{
                  width: "100%",
                  borderRadius: 10,
                  overflow: "hidden",
                  marginBottom: 12,
                  aspectRatio: "16 / 9",
                  background: `url(${article.image}) center/cover no-repeat`
                }}
              />
            )}
            <div className="headline">{article.title}</div>
            <div style={{ opacity: 0.68, fontSize: 13, lineHeight: 1.5 }}>{article.summary}</div>
            <div style={{ marginTop: 6, fontSize: 12, opacity: 0.5 }}>
              {article.source} • {formatPublished(article.publishedAt)}
            </div>
          </article>
        </a>
      ))}
    </div>
  );
}

function ArticlesFeed({
  articles,
  loadMore,
  hasMore,
  isLoading
}: {
  articles: Article[];
  loadMore: () => void;
  hasMore: boolean;
  isLoading: boolean;
}) {
  const sentinelRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!sentinelRef.current || !hasMore) return;
    const observer = new IntersectionObserver(
      (entries) => {
        if (entries[0].isIntersecting) {
          loadMore();
        }
      },
      { threshold: 0.5 }
    );
    observer.observe(sentinelRef.current);
    return () => observer.disconnect();
  }, [loadMore, hasMore]);

  return (
    <div className="card" style={{ padding: 0, overflow: "hidden" }}>
      {articles.map((article) => (
        <a
          href={article.url}
          key={article.id ?? article.url}
          target="_blank"
          rel="noreferrer"
          style={{ display: "block", padding: "18px 22px", borderBottom: "1px solid rgba(255,255,255,0.05)" }}
        >
          <div style={{ fontSize: 12, opacity: 0.55, marginBottom: 6 }}>
            {article.source} • {formatPublished(article.publishedAt)}
          </div>
          <div className="headline">{article.title}</div>
          {article.summary && article.summary.includes("<mark>") ? (
            <div
              style={{ opacity: 0.7, fontSize: 14, lineHeight: 1.6 }}
              dangerouslySetInnerHTML={{ __html: article.summary }}
            />
          ) : (
            <div style={{ opacity: 0.7, fontSize: 14, lineHeight: 1.6 }}>{article.summary}</div>
          )}
        </a>
      ))}
      <div ref={sentinelRef} style={{ padding: 18, textAlign: "center", opacity: 0.6 }}>
        {isLoading ? "Đang tải..." : hasMore ? "Kéo để tải thêm" : "Đã hết bài viết"}
      </div>
    </div>
  );
}

function SidebarStories({ articles }: { articles: Article[] }) {
  return (
    <div className="card scrollable">
      <h3 style={{ marginTop: 0, marginBottom: 12, fontSize: 18 }}>Phân tích chuyên sâu</h3>
      {articles.map((article) => (
        <a href={article.url} key={article.id ?? article.url} target="_blank" rel="noreferrer">
          <article style={{ marginBottom: 16 }}>
            <div className="headline" style={{ fontSize: 16 }}>
              {article.title}
            </div>
            <div style={{ opacity: 0.6, fontSize: 12 }}>{formatPublished(article.publishedAt)}</div>
          </article>
        </a>
      ))}
    </div>
  );
}

export default function Page() {
  const [search, setSearch] = useState("");
  const [category, setCategory] = useState("all");
  const [focusArticles, setFocusArticles] = useState<Article[]>([]);

  const { articles, hasMore, loadMore, isLoading } = useInfiniteArticles(search, category);

  useEffect(() => {
    setFocusArticles(articles.slice(0, 3));
  }, [articles]);

  const sidebarArticles = useMemo(() => articles.slice(3, 10), [articles]);

  return (
    <main className="grid-columns">
      <aside>
        <FeaturedInFocus articles={focusArticles} />
        <VideoPanel />
      </aside>
      <section>
        <div className="card" style={{ marginBottom: 18 }}>
          <div style={{ display: "flex", gap: 12, marginBottom: 12 }}>
            <div style={{ flex: 1, position: "relative" }}>
              <MagnifyingGlassIcon
                width={18}
                height={18}
                style={{ position: "absolute", top: 12, left: 12, opacity: 0.5 }}
              />
              <input
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder="Tìm kiếm tin tức, mã cổ phiếu..."
                style={{
                  width: "100%",
                  background: "rgba(255,255,255,0.05)",
                  border: "1px solid rgba(255,255,255,0.08)",
                  borderRadius: 999,
                  padding: "10px 16px 10px 36px",
                  color: "#fff"
                }}
              />
            </div>
          </div>
          <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
            {categories.map((cat) => (
              <button
                key={cat.id}
                onClick={() => setCategory(cat.id)}
                className={clsx("category-btn", cat.id === category && "category-btn--active")}
              >
                {cat.label}
              </button>
            ))}
          </div>
        </div>
        <ArticlesFeed articles={articles} hasMore={hasMore} loadMore={loadMore} isLoading={isLoading} />
      </section>
      <aside>
        <SidebarStories articles={sidebarArticles} />
        <div style={{ height: 18 }} />
        <MarketsPanel />
      </aside>
    </main>
  );
}

function useMarketsStream(): MarketSnapshot | null {
  const [snapshot, setSnapshot] = useState<MarketSnapshot | null>(null);
  const retryRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    let es: EventSource | null = null;

    const connect = () => {
      es = new EventSource("/api/markets/stream");
      es.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data) as MarketSnapshot;
          setSnapshot(data);
        } catch {
          // ignore
        }
      };
      es.onerror = () => {
        es?.close();
        if (!retryRef.current) {
          retryRef.current = setTimeout(() => {
            retryRef.current = null;
            connect();
          }, 5000);
        }
      };
    };

    connect();

    return () => {
      es?.close();
      if (retryRef.current) {
        clearTimeout(retryRef.current);
        retryRef.current = null;
      }
    };
  }, []);

  useEffect(() => {
    if (snapshot) return;
    let cancelled = false;
    fetch("/api/markets")
      .then((res) => res.json())
      .then((data) => {
        if (!cancelled) setSnapshot(data);
      })
      .catch(() => undefined);
    return () => {
      cancelled = true;
    };
  }, [snapshot]);

  return snapshot;
}



