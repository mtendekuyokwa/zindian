import mdx from "@mdx-js/rollup";
import { reactRouter } from "@react-router/dev/vite";
import tailwindcss from "@tailwindcss/vite";
import rehypeSlug from "rehype-slug";
import remarkGfm from "remark-gfm";
import rehypeLinkHosts from "./scripts/rehype-link-hosts.mjs";
import rehypeSections from "./scripts/rehype-sections.mjs";
import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";
import rehypeHighlight from 'rehype-highlight';
const appDir = fileURLToPath(new URL("./app/", import.meta.url));

export default defineConfig({
  plugins: [
    tailwindcss(),
    // Lessons are .mdx files. They must be compiled before React Router
    // processes them as route modules, hence enforce: "pre".
    {
      enforce: "pre",
      ...mdx({
        remarkPlugins: [remarkGfm],
        rehypePlugins: [rehypeSlug, rehypeLinkHosts,
           rehypeSections,rehypeHighlight],
        // Lets app/components/mdx.tsx replace plain elements such as links.
        providerImportSource: "@mdx-js/react",
      }),
    },
    reactRouter(),
  ],
  resolve: {
    tsconfigPaths: true,
    // tsconfig paths don't reach .mdx files, so "~/" is also aliased here.
    alias: [{ find: /^~\//, replacement: appDir }],
  },
});
