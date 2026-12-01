import { Link } from "react-router";

import type { Course } from "~/lib/curriculum";
import { lessonUrl } from "~/lib/curriculum";
import { useProgress } from "~/lib/progress";
import { CheckIcon } from "./Progress";

// A course drawn as one continuous line with a stop for every lesson.
// Projects are the larger yellow stops, so the "3–4 lessons, then build
// something" rhythm is visible at a glance.

export function RouteMap({ course }: { course: Course }) {
  const { completed } = useProgress();
  const firstOpen = course.sections
    .flatMap((s) => s.lessons)
    .find((l) => !completed.has(l.slug))?.slug;

  return (
    <ol className="routemap">
      {course.sections.map((section, si) => (
        <li key={section.slug} className="routemap-section">
          <div className="routemap-section-head">
            <span className="mono-label">Section {si + 1}</span>
            <h2>{section.title}</h2>
            <p>{section.description}</p>
          </div>

          {section.lessons.length === 0 ? (
            <div className="routemap-soon">
              <span className="routemap-stop soon" aria-hidden="true" />
              <span>Lessons for this section are being written.</span>
            </div>
          ) : (
            <ol className="routemap-stops">
              {section.lessons.map((lesson) => {
                const done = completed.has(lesson.slug);
                const isProject = lesson.type === "project";
                const next = lesson.slug === firstOpen;
                return (
                  <li
                    key={lesson.slug}
                    className={[
                      "routemap-row",
                      isProject ? "is-project" : "",
                      done ? "is-done" : "",
                      next ? "is-next" : "",
                    ].join(" ")}
                  >
                    <span className="routemap-stop" aria-hidden="true">
                      {done ? <CheckIcon size={isProject ? 16 : 12} /> : null}
                    </span>
                    <Link to={lessonUrl(lesson.slug)} className="routemap-link">
                      <span className="routemap-title">
                        {lesson.title}
                        {done && <span className="sr-only"> (completed)</span>}
                      </span>
                      <span className="routemap-desc">{lesson.description}</span>
                    </Link>
                    {next && !done && <span className="pill">Up next</span>}
                  </li>
                );
              })}
            </ol>
          )}
        </li>
      ))}
    </ol>
  );
}
