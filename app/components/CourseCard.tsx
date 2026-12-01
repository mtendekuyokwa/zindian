import { Link } from "react-router";

import {
  courseLessons,
  courseUrl,
  pathLessons,
  pathUrl,
  type Course,
  type LearningPath,
} from "~/lib/curriculum";
import { ProgressBar } from "./Progress";

function plural(n: number, word: string) {
  return `${n} ${word}${n === 1 ? "" : "s"}`;
}

export function PathCard({ path, index }: { path: LearningPath; index: number }) {
  const lessons = pathLessons(path);
  return (
    <Link to={pathUrl(path.slug)} className="card card-link">
      <span className="mono-label">Path {index + 1}</span>
      <h2 style={{ marginTop: 4 }}>{path.title}</h2>
      <p>{path.description}</p>
      <div className="card-meta">
        <span className="pill">{plural(path.courses.length, "course")}</span>
        <span className="pill">
          {lessons.length > 0 ? `${plural(lessons.length, "lesson")} published` : "Being written"}
        </span>
      </div>
      {lessons.length > 0 && (
        <div className="progress-wrap">
          <ProgressBar slugs={lessons.map((l) => l.slug)} label="Your progress" />
        </div>
      )}
    </Link>
  );
}

export function CourseCard({ path, course }: { path: LearningPath; course: Course }) {
  const lessons = courseLessons(course);
  const projects = lessons.filter((l) => l.type === "project").length;
  return (
    <Link to={courseUrl(path.slug, course.slug)} className="card card-link">
      <h3>{course.title}</h3>
      <p>{course.description}</p>
      <div className="card-meta">
        <span className="pill">{plural(course.sections.length, "section")}</span>
        {lessons.length > 0 ? (
          <>
            <span className="pill">{plural(lessons.length - projects, "lesson")}</span>
            {projects > 0 && (
              <span className="pill pill-project">{plural(projects, "project")}</span>
            )}
          </>
        ) : (
          <span className="pill">Being written</span>
        )}
      </div>
      {lessons.length > 0 && (
        <div className="progress-wrap">
          <ProgressBar slugs={lessons.map((l) => l.slug)} label="Your progress" />
        </div>
      )}
    </Link>
  );
}
