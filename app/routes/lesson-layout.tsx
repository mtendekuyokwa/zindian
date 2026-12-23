import { MDXProvider } from "@mdx-js/react";
import { useState } from "react";
import { Link, Outlet, useMatches } from "react-router";

import type { Route } from "./+types/lesson-layout";
import { BackToQuestions } from "~/components/BackToQuestions";
import { mdxComponents } from "~/components/mdx";
import { CheckIcon, MarkComplete } from "~/components/Progress";
import { NotFound } from "./not-found";
import {
  courseLessons,
  courseUrl,
  findLesson,
  lessonUrl,
  type Neighbour,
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
  const [contentsOpen, setContentsOpen] = useState(false);
  if (!entry || !slug) return <NotFound />;

  const { lesson, section, course, path } = entry;
  const { prev, next } = neighbours(slug);
  const isProject = lesson.type === "project";
  const colab = lesson.notebook ? colabUrl(lesson.notebook) : null;
  // When the pager crosses into another course or path, say where it goes.
  const pagerLabel = (dir: "Previous" | "Next", n: Neighbour) => {
    const where =
      n.path.slug !== path.slug
        ? n.path.title
        : n.course.slug !== course.slug
          ? n.course.title
          : "";
    return where ? `${dir} · ${where}` : dir;
  };

  return (
    <div className="wrap lesson-grid">
      <nav className="lesson-rail" aria-label={`Courses in ${path.title}`}>
        <Link to={pathUrl(path.slug)} className="rail-path">
          {path.title}
        </Link>
        <ol>
          {path.courses.map((c) => {
            const lessons = courseLessons(c);
            const done = lessons.filter((l) => completed.has(l.slug)).length;
            const current = c.slug === course.slug;
            return (
              <li key={c.slug} className={current ? "is-current" : ""}>
                <Link
                  to={courseUrl(path.slug, c.slug)}
                  aria-current={current ? "page" : undefined}
                >
                  {c.title}
                </Link>
                {lessons.length > 0 && (
                  <span
                    className="rail-count"
                    aria-hidden="true"
                    title={`${done} of ${lessons.length} lessons done`}
                  >
                    {done}/{lessons.length}
                  </span>
                )}
              </li>
            );
          })}
        </ol>
      </nav>

      <article className="lesson-main">
        <header className="lesson-head">
          <ol className="crumbs">
            <li>
              <Link to="/paths">Paths</Link>
            </li>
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
            <Link to={lessonUrl(prev.lesson.slug)} className="pager-link">
              <span className="mono-label">{pagerLabel("Previous", prev)}</span>
              <span>{prev.lesson.title}</span>
            </Link>
          ) : (
            <span />
          )}
          {next ? (
            <Link to={lessonUrl(next.lesson.slug)} className="pager-link pager-next">
              <span className="mono-label">{pagerLabel("Next", next)}</span>
              <span>{next.lesson.title}</span>
            </Link>
          ) : (
            <Link to="/paths" className="pager-link pager-next">
              <span className="mono-label">End of the course</span>
              <span>Back to all paths</span>
            </Link>
          )}
        </nav>
      </article>

      <aside
        className={`lesson-aside${contentsOpen ? " is-open" : ""}`}
        aria-label={`Contents of ${course.title}`}
      >
        <button
          type="button"
          className="contents-toggle"
          aria-expanded={contentsOpen}
          aria-controls="course-contents"
          onClick={() => setContentsOpen((open) => !open)}
        >
          <span>Course contents</span>
          <span aria-hidden="true">{contentsOpen ? "−" : "+"}</span>
        </button>
        <div className="lesson-aside-inner" id="course-contents">
          <Link to={courseUrl(path.slug, course.slug)} className="contents-course">
            {course.title}
          </Link>
          {course.sections.map((s) => (
            <details key={s.slug} open={s.slug === section.slug}>
              <summary>
                <span>{s.title}</span>
                <span className="contents-count">{s.lessons.length}</span>
              </summary>
              {s.lessons.length === 0 ? (
                <p className="contents-soon">Lessons for this section are being written.</p>
              ) : (
                <ol>
                  {s.lessons.map((l) => {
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
              )}
            </details>
          ))}
        </div>
      </aside>
    </div>
  );
}
