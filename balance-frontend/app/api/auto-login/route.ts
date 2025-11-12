const SUPERDESK_BASE = process.env.SUPERDESK_BASE_URL ?? "http://localhost:5000";
const ADMIN_EMAIL = process.env.BALANCE_ADMIN_EMAIL ?? "admin@balance.vn";
const ADMIN_PASSWORD = process.env.BALANCE_ADMIN_PASSWORD ?? "Balance2025!";

export async function GET() {
  try {
    const res = await fetch(`${SUPERDESK_BASE}/auth/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        username: ADMIN_EMAIL,
        password: ADMIN_PASSWORD,
        remember: true
      })
    });

    if (!res.ok) {
      throw new Error(`Superdesk login failed (${res.status})`);
    }

    const data = await res.json();
    const token = data?.token ?? data?.access_token ?? null;

    return Response.json(
      { ok: true, token, profile: data?.user },
      {
        headers: token
          ? {
              "Set-Cookie": `balance_token=${token}; Path=/; Max-Age=86400; HttpOnly; SameSite=Lax`
            }
          : undefined
      }
    );
  } catch (error) {
    return Response.json({ ok: false, error: (error as Error).message }, { status: 500 });
  }
}


