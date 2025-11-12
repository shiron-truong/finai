import { MongoClient, Db } from "mongodb";

const uri = process.env.MONGO_URI ?? "mongodb://localhost:27017/superdesk";

declare global {
  // eslint-disable-next-line no-var
  var _mongoClient: MongoClient | undefined;
}

async function getClient(): Promise<MongoClient> {
  if (global._mongoClient && global._mongoClient.topology?.isConnected()) {
    return global._mongoClient;
  }
  const client = new MongoClient(uri, {
    appName: "balance-frontend",
    maxPoolSize: 5
  });
  await client.connect();
  global._mongoClient = client;
  return client;
}

export async function getDb(): Promise<Db> {
  const client = await getClient();
  const dbName = process.env.MONGO_DB ?? "superdesk";
  return client.db(dbName);
}



