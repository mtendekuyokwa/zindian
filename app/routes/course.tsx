import { Link } from "react-router";

import type { Route } from "./+types/course";
import { ProgressBar } from "~/components/Progress";
import { RouteMap } from "~/components/RouteMap";
import { NotFound } from "./not-found";
import {
  courseLessons,
  courseNeighbours,
  courseUrl,
  findCourse,
  lessonUrl,
  pathNeighbours,
  pathUrl,
} from "~/lib/curriculum";
import { useProgress } from "~/lib/progress";
import { site } from "~/site.config";

export function meta({ params }: Route.MetaArgs) {
  const found = findCourse(params.pathSlug, params.courseSlug);
  if (!found) return [{ title: `Page not found | ${site.name}` }];
  return [
    { title: `${found.course.title} | ${site.name}` },
    { name: "description", content: found.course.description },
  ];
}

export default function CoursePage({ params }: Route.ComponentProps) {
  const found = findCourse(params.pathSlug, params.courseSlug);
  const { completed } = useProgress();
  if (!found) return <NotFound />;
  const { path, course } = found;
  const lessons = courseLessons(course);
  const next = lessons.find((l) => !completed.has(l.slug));
  const started = lessons.some((l) => completed.has(l.slug));
  const { prev, next: nextCourse } = courseNeighbours(path.slug, course.slug);
  const nextPath = pathNeighbours(path.slug).next;

  return (
    <div className="wrap">
      <header className="page-head">
        <ol className="crumbs">
          <li>
            <Link to="/paths">Paths</Link>
          </li>
          <li>
            <Link to={pathUrl(path.slug)}>{path.title}</Link>
          </li>
          <li aria-current="page">{course.title}</li>
        </ol>
        <h1 style={{ marginTop: 20 }}>{course.title}</h1>
        <p className="lede">{course.description}</p>
        {lessons.length > 0 && (
          <div style={{ marginTop: 28, maxWidth: 420 }}>
            <ProgressBar slugs={lessons.map((l) => l.slug)} label="Course progress" />
            {next ? (
              <Link
                className="btn btn-primary"
                style={{ marginTop: 20 }}
                to={lessonUrl(next.slug)}
              >
                {started ? `Continue: ${next.title}` : "Start the course"}
              </Link>
            ) : (
              <p style={{ marginTop: 16, fontWeight: 500 }}>
                You've finished every published lesson in this course.
              </p>
            )}
          </div>
        )}
      </header>
      <RouteMap course={course} />

      <nav className="lesson-pager" aria-label="Course navigation">
        {prev ? (
          <Link to={courseUrl(path.slug, prev.slug)} className="pager-link">
            <span className="mono-label">Previous course</span>
            <span>{prev.title}</span>
          </Link>
        ) : (
          <span />
        )}
        {nextCourse ? (
          <Link to={courseUrl(path.slug, nextCourse.slug)} className="pager-link pager-next">
            <span className="mono-label">Next course</span>
            <span>{nextCourse.title}</span>
          </Link>
        ) : nextPath ? (
          <Link to={pathUrl(nextPath.slug)} className="pager-link pager-next">
            <span className="mono-label">Next path</span>
            <span>{nextPath.title}</span>
          </Link>
        ) : (
          <Link to="/paths" className="pager-link pager-next">
            <span className="mono-label">End of the course</span>
            <span>Back to all paths</span>
          </Link>
        )}
      </nav>
    </div>
  );
}
