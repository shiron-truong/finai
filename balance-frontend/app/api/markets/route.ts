import { NextRequest } from "next/server";
import { getMarketSnapshot } from "@/lib/markets";

export async function GET(_req: NextRequest) {
  const snapshot = await getMarketSnapshot();
  return Response.json(snapshot);
}


