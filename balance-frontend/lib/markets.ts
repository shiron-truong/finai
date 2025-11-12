import { getDb } from "./mongo";

export type MarketSnapshot = {
  tickers: Array<{
    ticker: string;
    lastClose: number;
    change: number;
    changePct: number;
    volume: number;
    ts?: string;
  }>;
  vnindex: {
    value: number;
    change: number;
    changePct: number;
    ts: string | null;
  } | null;
};

export async function getMarketSnapshot(): Promise<MarketSnapshot> {
  const db = await getDb();
  const prices = db.collection("prices");
  const vnindexColl = db.collection("vnindex");

  const tickerDocs = await prices
    .aggregate([
      { $sort: { ticker: 1, ts: -1 } },
      {
        $group: {
          _id: "$ticker",
          lastClose: { $first: "$close" },
          prevClose: { $nth: ["$close", 1] },
          ts: { $first: "$ts" },
          volume: { $first: "$volume" }
        }
      },
      {
        $project: {
          ticker: "$_id",
          lastClose: 1,
          prevClose: 1,
          ts: {
            $cond: [
              { $eq: [{ $type: "$ts" }, "date"] },
              { $dateToString: { date: "$ts", format: "%Y-%m-%dT%H:%M:%S.%LZ" } },
              "$ts"
            ]
          },
          volume: 1,
          change: { $subtract: ["$lastClose", { $ifNull: ["$prevClose", "$lastClose"] }] }
        }
      },
      { $sort: { volume: -1 } },
      { $limit: 200 }
    ])
    .toArray();

  const vnDoc = await vnindexColl.find().sort({ ts: -1 }).limit(1).next();
  const vnPrev = await vnindexColl.find().sort({ ts: -1 }).skip(1).limit(1).next();

  return {
    tickers: tickerDocs.map((doc) => ({
      ticker: doc.ticker,
      lastClose: doc.lastClose,
      change: doc.change,
      changePct: doc.prevClose ? (doc.change / doc.prevClose) * 100 : 0,
      volume: doc.volume,
      ts: doc.ts
    })),
    vnindex: vnDoc
      ? {
          value: vnDoc.value,
          change: vnPrev ? vnDoc.value - vnPrev.value : 0,
          changePct: vnPrev ? ((vnDoc.value - vnPrev.value) / vnPrev.value) * 100 : 0,
          ts:
            vnDoc.ts instanceof Date
              ? vnDoc.ts.toISOString()
              : typeof vnDoc.ts === "string"
              ? vnDoc.ts
              : null
        }
      : null
  };
}



