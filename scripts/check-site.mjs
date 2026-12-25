// Checks the built site for broken internal links and broken "#anchor" links
// (every knowledge-check question links to a heading). Run after `npm run build`:
//
//   node scripts/check-site.mjs

import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";

const root = "build/client";
if (!existsSync(root)) {
  console.error("build/client not found. Run `npm run build` first.");
  process.exit(1);
}

function htmlFiles(dir) {
  return readdirSync(dir).flatMap((name) => {
    const full = join(dir, name);
    if (statSync(full).isDirectory()) return htmlFiles(full);
    return name.endsWith(".html") && name !== "__spa-fallback.html" ? [full] : [];
  });
}

function decode(s) {
  return s.replace(/&amp;/g, "&").replace(/&#x27;/g, "'").replace(/&quot;/g, '"');
}

function targetExists(path) {
  const clean = decodeURIComponent(path.split("#")[0].split("?")[0]).replace(/\/$/, "");
  if (clean === "") return existsSync(join(root, "index.html"));
  return (
    existsSync(join(root, clean, "index.html")) ||
    (existsSync(join(root, clean)) && statSync(join(root, clean)).isFile())
  );
}

const problems = [];
const pages = htmlFiles(root);

for (const file of pages) {
  const html = readFileSync(file, "utf8");
  const page = "/" + relative(root, file).replace(/index\.html$/, "").replace(/\/$/, "");
  const ids = new Set([...html.matchAll(/\sid="([^"]+)"/g)].map((m) => decode(m[1])));

  for (const m of html.matchAll(/\shref="([^"]+)"/g)) {
    const href = decode(m[1]);
    if (href.startsWith("#")) {
      if (href.length > 1 && !ids.has(href.slice(1)))
        problems.push(`${page}: anchor ${href} has no matching id`);
    } else if (href.startsWith("/") && !href.startsWith("//")) {
      if (href.startsWith("/assets/") || href === "/favicon.ico") continue;
      if (!targetExists(href)) problems.push(`${page}: link to ${href} goes nowhere`);
      const hash = href.split("#")[1];
      if (hash && targetExists(href)) {
        const target = join(root, href.split("#")[0].replace(/\/$/, ""), "index.html");
        const targetHtml = readFileSync(target, "utf8");
        if (!targetHtml.includes(`id="${hash}"`))
          problems.push(`${page}: link to ${href} has no matching id on that page`);
      }
    }
  }

  // Images on this site must exist, and need alt text for screen readers.
  for (const m of html.matchAll(/<img\b[^>]*>/g)) {
    const tag = m[0];
    const src = decode(tag.match(/\ssrc="([^"]+)"/)?.[1] ?? "");
    if (src.startsWith("/") && !src.startsWith("//") && !targetExists(src))
      problems.push(`${page}: image ${src} does not exist`);
    if (!/\salt="[^"]*"/.test(tag)) problems.push(`${page}: image ${src} is missing an alt attribute`);
  }

  if (page.startsWith("/lessons/")) {
    if (!html.includes("<h1")) problems.push(`${page}: no <h1>`);
    if (!/<h2[^>]*>Assignment<\/h2>/.test(html))
      problems.push(`${page}: lesson body did not render (no Assignment heading)`);
  }
}

if (problems.length) {
  console.error(`${problems.length} problem(s) in ${pages.length} pages:`);
  for (const p of problems) console.error("  - " + p);
  process.exit(1);
}
console.log(`Checked ${pages.length} pages: all internal links, anchors and images resolve.`);
