import { NextRequest } from "next/server";
import { getDb } from "@/lib/mongo";
import { getEsClient } from "@/lib/elasticsearch";

const PAGE_SIZE_DEFAULT = 20;
const PAGE_SIZE_MAX = 50;
const ES_INDEX = process.env.ELASTICSEARCH_INDEX ?? "balance_articles";

export async function GET(req: NextRequest) {
  const { searchParams } = new URL(req.url);
  const page = Math.max(parseInt(searchParams.get("page") ?? "1", 10), 1);
  const limitRaw = parseInt(searchParams.get("pageSize") ?? `${PAGE_SIZE_DEFAULT}`, 10);
  const pageSize = Math.min(Math.max(limitRaw, 5), PAGE_SIZE_MAX);
  const search = searchParams.get("q");
  const category = searchParams.get("category");

  const db = await getDb();
  const collection = db.collection("articles");

  // Use Elasticsearch when search query present
  if (search) {
    const es = getEsClient();
    const from = (page - 1) * pageSize;
    const result = await es.search({
      index: ES_INDEX,
      from,
      size: pageSize,
      query: {
        multi_match: {
          query: search,
          fields: ["title^3", "summary^2", "body"]
        }
      },
      highlight: {
        pre_tags: ["<mark>"],
        post_tags: ["</mark>"],
        fields: {
          summary: {},
          body: {}
        }
      }
    });

    const hits = result.hits.hits ?? [];
    const urls = hits
      .map((hit) => (hit._source as { url?: string } | undefined)?.url)
      .filter((url): url is string => Boolean(url));

    const docs = await collection
      .find({ url: { $in: urls } })
      .project({
        title: 1,
        summary: 1,
        published_at: 1,
        source: 1,
        url: 1,
        categories: 1,
        images: { $slice: 1 }
      })
      .toArray();

    const docMap = new Map(docs.map((doc) => [doc.url, doc]));

    const formatted = hits
      .map((hit) => {
        const url = (hit._source as { url?: string } | undefined)?.url;
        if (!url) return null;
        const item = docMap.get(url);
        if (!item) return null;
        const highlight = hit.highlight?.summary?.[0] ?? hit.highlight?.body?.[0];
        return {
          id: item._id?.toString(),
          title: item.title,
          summary: highlight ?? item.summary,
          source: item.source,
          url: item.url,
          category: Array.isArray(item.categories) ? item.categories[0] : item.categories,
          image: Array.isArray(item.images) ? item.images[0] : undefined,
          publishedAt: item.published_at instanceof Date ? item.published_at.toISOString() : item.published_at
        };
      })
      .filter(Boolean);

    const total = typeof result.hits.total === "number" ? result.hits.total : result.hits.total?.value ?? 0;

    return Response.json({
      data: formatted,
      pagination: {
        page,
        pageSize,
        total,
        hasMore: page * pageSize < total
      }
    });
  }

  const query: Record<string, unknown> = {};
  if (category && category !== "all") {
    query["categories"] = category;
  }

  const cursor = collection
    .find(query)
    .project({
      title: 1,
      summary: 1,
      published_at: 1,
      source: 1,
      url: 1,
      categories: 1,
      images: { $slice: 1 }
    })
    .sort({ published_at: -1 })
    .skip((page - 1) * pageSize)
    .limit(pageSize);

  const items = await cursor.toArray();
  const formatted = items.map((item) => ({
    id: item._id?.toString(),
    title: item.title,
    summary: item.summary,
    source: item.source,
    url: item.url,
    category: Array.isArray(item.categories) ? item.categories[0] : item.categories,
    image: Array.isArray(item.images) ? item.images[0] : undefined,
    publishedAt: item.published_at instanceof Date ? item.published_at.toISOString() : item.published_at
  }));

  const total = await collection.countDocuments(query);

  return Response.json({
    data: formatted,
    pagination: {
      page,
      pageSize,
      total,
      hasMore: page * pageSize < total
    }
  });
}


