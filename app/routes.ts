import {
  type RouteConfig,
  index,
  layout,
  route,
} from "@react-router/dev/routes";
import { existsSync, readdirSync, statSync } from "node:fs";
import { join, relative, resolve } from "node:path";

import { allLessons } from "./lib/curriculum";

// Each lesson's .mdx file is its own route, so a page only downloads its own
// lesson. Before building the routes we check that the manifest and the files
// on disk agree; any mismatch stops the build with a clear message.

const contentDir = resolve(process.cwd(), "content/en");
const lessons = allLessons();

function mdxFilesUnder(dir: string): string[] {
  return readdirSync(dir).flatMap((name) => {
    const full = join(dir, name);
    if (statSync(full).isDirectory()) return mdxFilesUnder(full);
    return name.endsWith(".mdx") ? [relative(contentDir, full)] : [];
  });
}

const problems: string[] = [];
const seen = new Set<string>();
for (const { lesson, file } of lessons) {
  if (seen.has(lesson.slug))
    problems.push(`Two lessons use the slug "${lesson.slug}". Slugs must be unique.`);
  seen.add(lesson.slug);
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(lesson.slug))
    problems.push(`Slug "${lesson.slug}" must be lowercase words joined by hyphens.`);
  if (!existsSync(join(contentDir, file)))
    problems.push(`"${lesson.title}" is in curriculum.ts but content/en/${file} does not exist.`);
  if (lesson.notebook && !existsSync(resolve(process.cwd(), "public/notebooks", lesson.notebook)))
    problems.push(`"${lesson.title}" lists notebook public/notebooks/${lesson.notebook}, which does not exist.`);
}
const listed = new Set(lessons.map((l) => l.file));
for (const file of mdxFilesUnder(contentDir)) {
  const normalised = file.split("\\").join("/");
  if (!listed.has(normalised))
    problems.push(`content/en/${normalised} exists but is not listed in content/en/curriculum.ts.`);
}
if (problems.length > 0) {
  throw new Error(
    `The curriculum has ${problems.length} problem(s):\n  - ${problems.join("\n  - ")}`,
  );
}

export default [
  index("routes/home.tsx"),
  route("paths", "routes/paths.tsx"),
  route("paths/:pathSlug", "routes/path.tsx"),
  route("paths/:pathSlug/courses/:courseSlug", "routes/course.tsx"),
  layout(
    "routes/lesson-layout.tsx",
    lessons.map(({ lesson, file }) =>
      route(`lessons/${lesson.slug}`, `../content/en/${file}`, {
        id: `lesson/${lesson.slug}`,
      }),
    ),
  ),
  route("*", "routes/not-found.tsx"),
] satisfies RouteConfig;
