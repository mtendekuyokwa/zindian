import { Link } from "react-router";

import type { Route } from "./+types/path";
import { CourseCard } from "~/components/CourseCard";
import { NotFound } from "./not-found";
import { curriculum, findPath, pathNeighbours, pathUrl } from "~/lib/curriculum";
import { site } from "~/site.config";

export function meta({ params }: Route.MetaArgs) {
  const path = findPath(params.pathSlug);
  if (!path) return [{ title: `Page not found | ${site.name}` }];
  return [
    { title: `${path.title} | ${site.name}` },
    { name: "description", content: path.description },
  ];
}

export default function PathPage({ params }: Route.ComponentProps) {
  const path = findPath(params.pathSlug);
  if (!path) return <NotFound />;
  const index = curriculum.indexOf(path);
  const { prev, next } = pathNeighbours(path.slug);

  return (
    <div className="wrap">
      <header className="page-head">
        <ol className="crumbs">
          <li>
            <Link to="/paths">Paths</Link>
          </li>
          <li aria-current="page">{path.title}</li>
        </ol>
        <p className="mono-label" style={{ marginTop: 20 }}>
          Path {index + 1} of {curriculum.length}
        </p>
        <h1>{path.title}</h1>
        <p className="lede">{path.description}</p>
      </header>
      <div className="card-grid">
        {path.courses.map((course) => (
          <CourseCard key={course.slug} path={path} course={course} />
        ))}
      </div>

      <nav className="lesson-pager" aria-label="Path navigation">
        {prev ? (
          <Link to={pathUrl(prev.slug)} className="pager-link">
            <span className="mono-label">Previous path</span>
            <span>{prev.title}</span>
          </Link>
        ) : (
          <span />
        )}
        {next ? (
          <Link to={pathUrl(next.slug)} className="pager-link pager-next">
            <span className="mono-label">Next path</span>
            <span>{next.title}</span>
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
