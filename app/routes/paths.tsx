import type { Route } from "./+types/paths";
import { PathCard } from "~/components/CourseCard";
import { curriculum } from "~/lib/curriculum";
import { site } from "~/site.config";

export function meta({}: Route.MetaArgs) {
  return [
    { title: `All paths | ${site.name}` },
    {
      name: "description",
      content: "Foundations, Machine Learning, and Competing on Zindi. Take them in order.",
    },
  ];
}

export default function Paths() {
  return (
    <div className="wrap">
      <header className="page-head">
        <h1>All paths</h1>
        <p className="lede">
          Take the paths in order. Each one assumes you've finished the one
          before it.
        </p>
      </header>
      <div className="card-grid">
        {curriculum.map((path, i) => (
          <PathCard key={path.slug} path={path} index={i} />
        ))}
      </div>
    </div>
  );
}
