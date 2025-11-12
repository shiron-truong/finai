import type { MetadataRoute } from "next";

const name = "Balance 2025";
const shortName = "Balance";
const description = "Bloomberg-style thị trường Việt Nam với dữ liệu realtime.";

export default function manifest(): MetadataRoute.Manifest {
  return {
    name,
    short_name: shortName,
    description,
    start_url: "/",
    display: "standalone",
    background_color: "#060606",
    theme_color: "#0b0b0b",
    lang: "vi",
    icons: [
      {
        src: "/balance-icon.svg",
        sizes: "192x192",
        type: "image/svg+xml"
      },
      {
        src: "/balance-icon.svg",
        sizes: "512x512",
        type: "image/svg+xml",
        purpose: "any maskable"
      }
    ]
  };
}


