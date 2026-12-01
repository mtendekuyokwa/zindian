import { MDXProvider } from "@mdx-js/react";
import { Link, Outlet, useMatches } from "react-router";

import type { Route } from "./+types/lesson-layout";
import { BackToQuestions } from "~/components/BackToQuestions";
import { mdxComponents } from "~/components/mdx";
import { CheckIcon, MarkComplete } from "~/components/Progress";
import { NotFound } from "./not-found";
import {
  courseUrl,
  findLesson,
  lessonUrl,
  neighbours,
  pathUrl,
} from "~/lib/curriculum";
import { useProgress } from "~/lib/progress";
import { colabUrl, notebookDownloadUrl, site } from "~/site.config";

// Every lesson route has the id "lesson/<slug>" (see app/routes.ts).
function useLessonSlug(): string | undefined {
  const matches = useMatches();
  const id = matches[matches.length - 1]?.id ?? "";
  return id.startsWith("lesson/") ? id.slice("lesson/".length) : undefined;
}

export function meta({ matches }: Route.MetaArgs) {
  const id = matches[matches.length - 1]?.id ?? "";
  const entry = findLesson(id.replace(/^lesson\//, ""));
  if (!entry) return [{ title: site.name }];
  return [
    { title: `${entry.lesson.title} | ${site.name}` },
    { name: "description", content: entry.lesson.description },
  ];
}

export default function LessonLayout() {
  const slug = useLessonSlug();
  const entry = slug ? findLesson(slug) : undefined;
  const { completed } = useProgress();
  if (!entry || !slug) return <NotFound />;

  const { lesson, section, course, path } = entry;
  const { prev, next } = neighbours(slug);
  const isProject = lesson.type === "project";
  const colab = lesson.notebook ? colabUrl(lesson.notebook) : null;

  return (
    <div className="wrap lesson-grid">
      <article className="lesson-main">
        <header className="lesson-head">
          <ol className="crumbs">
            <li>
              <Link to={pathUrl(path.slug)}>{path.title}</Link>
            </li>
            <li>
              <Link to={courseUrl(path.slug, course.slug)}>{course.title}</Link>
            </li>
            <li>{section.title}</li>
          </ol>
          {isProject && (
            <span className="pill pill-project" style={{ marginTop: 20 }}>
              Project
            </span>
          )}
          <h1>{lesson.title}</h1>
          <p className="lede">{lesson.description}</p>
        </header>

        {lesson.notebook && (
          <div className="notebook-box" id="notebook">
            <div>
              <p className="notebook-title">
                {isProject ? "Starter notebook for this project" : "Practice notebook for this lesson"}
              </p>
              <p className="notebook-help">
                {colab
                  ? "Open it in Colab, then choose File → Save a copy in Drive so your work is kept."
                  : "Download it, then in Google Colab choose File → Upload notebook."}
              </p>
            </div>
            <div className="notebook-actions">
              {colab && (
                <a className="btn btn-primary" href={colab} target="_blank" rel="noreferrer">
                  Open in Colab
                </a>
              )}
              <a
                className={colab ? "btn btn-ghost" : "btn btn-primary"}
                href={notebookDownloadUrl(lesson.notebook)}
                download
              >
                Download notebook
              </a>
            </div>
          </div>
        )}

        <div className="prose lesson-body">
          <MDXProvider components={mdxComponents}>
            <Outlet />
          </MDXProvider>
        </div>
        <BackToQuestions key={slug} />

        <aside className="help-box" aria-label="Getting help">
          <p className="note-title">Stuck?</p>
          <p>
            {site.help.url ? (
              <>
                Ask in <a href={site.help.url}>{site.help.label}</a>.
              </>
            ) : (
              <>
                Ask on the <a href={site.zindiUrl}>Zindi</a> discussion boards
                or in {site.help.label}.
              </>
            )}{" "}
            Read <Link to={lessonUrl("asking-for-help")}>Asking for help</Link>{" "}
            first so people can answer quickly.
          </p>
        </aside>

        <div className="lesson-complete">
          <MarkComplete slug={slug} isProject={isProject} />
        </div>

        <nav className="lesson-pager" aria-label="Lesson navigation">
          {prev ? (
            <Link to={lessonUrl(prev.slug)} className="pager-link">
              <span className="mono-label">Previous</span>
              <span>{prev.title}</span>
            </Link>
          ) : (
            <span />
          )}
          {next ? (
            <Link to={lessonUrl(next.slug)} className="pager-link pager-next">
              <span className="mono-label">Next</span>
              <span>{next.title}</span>
            </Link>
          ) : (
            <Link to={courseUrl(path.slug, course.slug)} className="pager-link pager-next">
              <span className="mono-label">End of published lessons</span>
              <span>Back to {course.title}</span>
            </Link>
          )}
        </nav>
      </article>

      <aside className="lesson-aside" aria-label={`Lessons in ${section.title}`}>
        <p className="mono-label">{section.title}</p>
        <ol>
          {section.lessons.map((l) => {
            const done = completed.has(l.slug);
            return (
              <li key={l.slug} className={l.slug === slug ? "is-current" : ""}>
                <span
                  className={[
                    "aside-dot",
                    l.type === "project" ? "is-project" : "",
                    done ? "is-done" : "",
                  ].join(" ")}
                  aria-hidden="true"
                >
                  {done && <CheckIcon size={10} />}
                </span>
                <Link
                  to={lessonUrl(l.slug)}
                  aria-current={l.slug === slug ? "page" : undefined}
                >
                  {l.title}
                </Link>
              </li>
            );
          })}
        </ol>
      </aside>
    </div>
  );
}
