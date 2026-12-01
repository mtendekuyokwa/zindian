import type { Config } from "@react-router/dev/config";

import { allUrls } from "./app/lib/curriculum";

export default {
  // Static site: every page is rendered to HTML at build time, so it can be
  // hosted anywhere (Netlify, Vercel, Cloudflare Pages, GitHub Pages...).
  ssr: false,
  prerender: allUrls,
} satisfies Config;
