import { getMarketSnapshot } from "@/lib/markets";

export async function GET() {
  const encoder = new TextEncoder();

  const stream = new ReadableStream({
    async start(controller) {
      const push = async () => {
        try {
          const snapshot = await getMarketSnapshot();
          controller.enqueue(encoder.encode(`data: ${JSON.stringify(snapshot)}\n\n`));
        } catch (error) {
          controller.enqueue(
            encoder.encode(`event: error\ndata: ${(error as Error).message}\n\n`)
          );
        }
      };

      await push();
      const interval = setInterval(push, 3000);

      controller.enqueue(encoder.encode(`event: ping\ndata: ${Date.now()}\n\n`));

      controller.oncancel = () => {
        clearInterval(interval);
      };
    }
  });

  return new Response(stream, {
    headers: {
      "Content-Type": "text/event-stream",
      "Cache-Control": "no-cache",
      Connection: "keep-alive",
      "Access-Control-Allow-Origin": "*"
    }
  });
}



