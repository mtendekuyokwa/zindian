import { Link } from "react-router";

import { courseUrl, curriculum, pathLessons } from "~/lib/curriculum";
import { useProgress } from "~/lib/progress";

// The whole curriculum as one line: three paths, each a run of courses.
// Courses with lessons written are solid stops; planned ones are hollow.
// Your progress fills the line in yellow.

export function Journey() {
  const { countDone } = useProgress();
  const allSlugs = curriculum.flatMap(pathLessons).map((l) => l.slug);
  const done = countDone(allSlugs);

  return (
    <div className="journey" aria-label="The course at a glance">
      {curriculum.map((path, pi) => (
        <div key={path.slug} className="journey-path">
          <div className="journey-path-head">
            <span className="mono-label">Path {pi + 1}</span>
            <Link to={`/paths/${path.slug}`} className="journey-path-title">
              {path.title}
            </Link>
          </div>
          <ol className="journey-stops">
            {path.courses.map((course) => {
              const lessons = course.sections.flatMap((s) => s.lessons);
              const ready = lessons.length > 0;
              const courseDone = ready && countDone(lessons.map((l) => l.slug)) === lessons.length;
              return (
                <li
                  key={course.slug}
                  className={[
                    "journey-stop",
                    ready ? "is-ready" : "is-planned",
                    courseDone ? "is-done" : "",
                  ].join(" ")}
                >
                  <span className="journey-dot" aria-hidden="true" />
                  <Link to={courseUrl(path.slug, course.slug)}>{course.title}</Link>
                  {!ready && <span className="journey-soon">Planned</span>}
                </li>
              );
            })}
          </ol>
        </div>
      ))}
      <p className="journey-foot">
        {done > 0
          ? `You've completed ${done} of ${allSlugs.length} published lessons and projects.`
          : `${allSlugs.length} lessons and projects published so far, with more being written.`}
      </p>
    </div>
  );
}
