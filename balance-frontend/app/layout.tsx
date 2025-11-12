"use client";

import "./globals.css";
import { useEffect, useState } from "react";
import clsx from "clsx";

export const metadata = {
  title: "Balance 2025",
  description: "Bloomberg-style VN Markets - Demo"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const [darkMode, setDarkMode] = useState(true);
  const [loginStatus, setLoginStatus] = useState<"idle" | "success" | "error">("idle");

  useEffect(() => {
    const autoLogin = async () => {
      if (typeof window === "undefined") return;
      if (window.localStorage.getItem("balanceAutoLogin") === "done") return;
      try {
        const res = await fetch("/api/auto-login", { method: "GET", cache: "no-store" });
        if (!res.ok) throw new Error("login failed");
        const data = await res.json();
        if (data.ok) {
          window.localStorage.setItem("balanceAutoLogin", "done");
          setLoginStatus("success");
        } else {
          setLoginStatus("error");
        }
      } catch {
        setLoginStatus("error");
      }
    };
    autoLogin();
  }, []);

  useEffect(() => {
    if (typeof window === "undefined" || !("serviceWorker" in navigator)) return;
    const register = async () => {
      try {
        await navigator.serviceWorker.register("/sw.js");
      } catch (err) {
        console.warn("Service worker registration failed", err);
      }
    };
    register();
  }, []);

  return (
    <html lang="vi" data-theme={darkMode ? "dark" : "light"}>
      <body className={clsx(darkMode ? "theme-dark" : "theme-light")}>
        <div style={{ padding: "18px 28px" }}>
          <header style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 24 }}>
            <div>
              <div style={{ fontSize: 12, opacity: 0.6, letterSpacing: 2 }}>BALANCE</div>
              <div style={{ fontSize: 26, fontWeight: 700 }}>Bloomberg Asia Vietnam</div>
              <div style={{ fontSize: 12, opacity: 0.5 }}>
                Trạng thái đăng nhập CMS:{" "}
                {loginStatus === "idle"
                  ? "Đang đăng nhập..."
                  : loginStatus === "success"
                  ? "Đã đăng nhập"
                  : "Lỗi"}
              </div>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
              <button
                onClick={() => setDarkMode((v) => !v)}
                style={{
                  padding: "8px 14px",
                  borderRadius: 999,
                  border: "1px solid rgba(255,255,255,0.14)",
                  background: "rgba(255,255,255,0.04)",
                  color: "#fff",
                  cursor: "pointer"
                }}
              >
                {darkMode ? "🌙" : "☀️"} Dark mode
              </button>
              <a
                href="http://localhost:8080"
                style={{
                  padding: "8px 14px",
                  borderRadius: 999,
                  border: "1px solid rgba(255,255,255,0.14)",
                  background: "rgba(0,122,255,0.2)",
                  color: "#4da2ff",
                  fontWeight: 600
                }}
              >
                Superdesk CMS
              </a>
            </div>
          </header>
          {children}
        </div>
      </body>
    </html>
  );
}



