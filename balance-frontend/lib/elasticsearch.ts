import { Client } from "@elastic/elasticsearch";

const node = process.env.ELASTICSEARCH_URL ?? "http://localhost:9200";

declare global {
  // eslint-disable-next-line no-var
  var _esClient: Client | undefined;
}

export function getEsClient(): Client {
  if (global._esClient) {
    return global._esClient;
  }
  const client = new Client({
    node,
    auth:
      process.env.ELASTICSEARCH_USERNAME && process.env.ELASTICSEARCH_PASSWORD
        ? {
            username: process.env.ELASTICSEARCH_USERNAME,
            password: process.env.ELASTICSEARCH_PASSWORD
          }
        : undefined,
    tls:
      process.env.ELASTICSEARCH_TLS === "true"
        ? {
            rejectUnauthorized: false
          }
        : undefined
  });
  global._esClient = client;
  return client;
}



